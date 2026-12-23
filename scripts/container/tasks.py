"""Tasks that run inside the CTFd container, using CTFd's own code.

Started by scripts/dfctfd.py. Messages go to stderr; stdout carries only JSON.
"""

import contextlib
import ipaddress
import json
import os
import secrets
import sys
from collections import Counter
from pathlib import Path

BRANDING = Path("/opt/dfctfd-branding")


def setting(name):
    return os.environ.get(f"DFCTFD_{name}", "").strip()


def say(message):
    print(message, file=sys.stderr)


def check_settings():
    mode = setting("MODE")
    if mode not in ("local", "online"):
        sys.exit("MODE in .env must be local or online.")
    if mode == "local":
        return
    missing = [n for n in ("MAIL_SERVER", "MAIL_PORT", "MAILFROM_ADDR") if not os.environ.get(n)]
    missing += [n for n in ("ALLOWED_EMAIL_DOMAINS", "REGISTRATION_CODE") if not setting(n)]
    if missing:
        sys.exit("MODE=online also needs these in .env: " + ", ".join(missing))
    with contextlib.suppress(ValueError):
        ipaddress.ip_address(os.environ["SITE_ADDRESS"])
        sys.exit("MODE=online needs a domain in SITE_ADDRESS, not an IP address.")


def apply_access():
    """Decide who can register. Everything else requires signing in."""
    from CTFd.utils import set_config

    online = setting("MODE") == "online"
    set_config("challenge_visibility", "private")
    set_config("account_visibility", "private")
    set_config("score_visibility", "private")
    set_config("registration_visibility", "public" if online else "private")
    set_config("verify_emails", online)
    set_config("domain_whitelist", setting("ALLOWED_EMAIL_DOMAINS") if online else None)
    set_config("registration_code", setting("REGISTRATION_CODE") if online else None)
    set_config("team_size", setting("TEAM_SIZE"))
    say(f"Access rules applied for {setting('MODE')} mode.")


# CTFd opens registration, and marks itself set up, before it saves the
# administrator. This setting makes the next start finish an interrupted setup.
UNFINISHED = "dfctfd_setup_unfinished"


def submit_setup_form(app):
    """Send the same form the browser setup page sends."""
    with app.test_client() as client:
        base = {"base_url": f"https://{os.environ['SITE_ADDRESS']}"}
        client.get("/setup", **base)
        with client.session_transaction(**base) as session:
            nonce = session["nonce"]
        client.post(
            "/setup",
            data={
                "nonce": nonce,
                "ctf_name": setting("EVENT_NAME"),
                "ctf_description": "Capture the flag",
                "user_mode": "teams",
                "name": setting("ADMIN_NAME"),
                "email": setting("ADMIN_EMAIL"),
                "password": setting("ADMIN_PASSWORD"),
            },
            **base,
        )


def add_pages():
    from CTFd.cache import clear_pages
    from CTFd.models import Pages, db

    for route, title, file, kind in (
        ("index", setting("EVENT_NAME"), "index.html", "html"),
        ("rules", "Rules", "rules.md", "markdown"),
    ):
        page = Pages.query.filter_by(route=route).first()
        if page is None:
            page = Pages(route=route, draft=False, hidden=False, auth_required=False)
            db.session.add(page)
        page.title = title
        page.format = kind
        page.content = (BRANDING / "pages" / file).read_text(encoding="utf-8")
    db.session.commit()
    clear_pages()


def setup(app):
    from CTFd.models import Admins
    from CTFd.utils import get_config, set_config
    from CTFd.utils.config import is_setup

    check_settings()
    if is_setup() and not get_config(UNFINISHED):
        say("Already set up. Existing settings were kept.")
        return

    if not is_setup() or Admins.query.first() is None:
        set_config(UNFINISHED, True)
        set_config("setup", False)
        submit_setup_form(app)
        if not is_setup() or Admins.query.first() is None:
            sys.exit("CTFd rejected the setup. Check the ADMIN_ values in .env.")
    apply_access()
    set_config("ctf_theme", "dfctf")
    set_config("theme_header", (BRANDING / "header.html").read_text(encoding="utf-8"))
    add_pages()
    set_config(UNFINISHED, False)
    say(f"Setup finished. Sign in as {setting('ADMIN_NAME')}.")


def configure(app):
    from CTFd.utils import get_config
    from CTFd.utils.config import is_setup

    check_settings()
    if not is_setup() or get_config(UNFINISHED):
        sys.exit("Setup has not finished yet. Run: python scripts/dfctfd.py up")
    apply_access()


def accounts(app):
    from CTFd.cache import clear_standings
    from CTFd.models import Teams, Users, db
    from CTFd.utils.validators import validate_email

    rows = [
        {key: (row.get(key) or "").strip() for key in ("name", "email", "team")}
        for row in json.load(sys.stdin)
    ]
    limit = int(setting("TEAM_SIZE"))
    names = Counter(row["name"].casefold() for row in rows)
    emails = Counter(row["email"].casefold() for row in rows)
    teams = Counter(row["team"] for row in rows if row["team"])
    problems = [] if rows else ["The file has no players."]
    for number, row in enumerate(rows, start=2):
        name, email = row["name"], row["email"]
        if not name or len(name) > 128 or validate_email(name):
            problems.append(f"Line {number}: name is empty, too long, or an email address.")
        elif names[name.casefold()] > 1 or Users.query.filter_by(name=name).first():
            problems.append(f"Line {number}: the name {name} is already used.")
        if not validate_email(email):
            problems.append(f"Line {number}: {email or 'the email'} is not a valid address.")
        elif emails[email.casefold()] > 1 or Users.query.filter_by(email=email).first():
            problems.append(f"Line {number}: the email {email} is already used.")
    for team, size in teams.items():
        if size > limit:
            problems.append(f"Team {team} has {size} players. The limit is {limit}.")
        if Teams.query.filter_by(name=team).first():
            problems.append(f"Team {team} already exists.")
    if problems:
        sys.exit("No accounts were created.\n" + "\n".join(problems))

    created, saved_teams = [], {}
    for row in rows:
        password = secrets.token_urlsafe(9)
        user = Users(name=row["name"], email=row["email"], password=password, verified=True)
        db.session.add(user)
        db.session.flush()
        team_password = ""
        if row["team"]:
            if row["team"] not in saved_teams:
                team_password = secrets.token_urlsafe(9)
                team = Teams(name=row["team"], password=team_password, captain_id=user.id)
                db.session.add(team)
                db.session.flush()
                saved_teams[row["team"]] = (team, team_password)
            team, team_password = saved_teams[row["team"]]
            user.team_id = team.id
        created.append({**row, "password": password, "team_password": team_password})
    db.session.commit()
    clear_standings()
    return created


def status(app):
    from CTFd.utils.config import is_setup

    return {"setup": bool(is_setup())}


def restore(app, path):
    from CTFd.utils.exports import import_ctf

    # CTFd's own command hides errors. Calling the function directly does not.
    import_ctf(path)


TASKS = {task.__name__: task for task in (setup, configure, accounts, status, restore)}

if __name__ == "__main__":
    # CTFd prints while starting and importing. Keep that out of the JSON.
    with contextlib.redirect_stdout(sys.stderr):
        from CTFd import create_app

        application = create_app()
        with application.app_context():
            result = TASKS[sys.argv[1]](application, *sys.argv[2:])
    if result is not None:
        json.dump(result, sys.stdout)
