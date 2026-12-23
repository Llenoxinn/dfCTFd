"""Starts a throwaway copy of the whole site and plays through an event on it.

    python -m unittest -v tests.test_site

It uses its own project name, ports and volumes, so a real event is not touched.
"""

import csv
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tests.browser import Browser

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://localhost:18443"
PLAYERS = 100

os.environ.update(
    COMPOSE_PROJECT_NAME="dfctfd-test",
    COMPOSE_PATH_SEPARATOR=",",
    COMPOSE_FILE="compose.yaml,tests/compose.test.yaml",
)


def run(*command, ok=True, text=None):
    result = subprocess.run(
        [str(part) for part in command], cwd=ROOT, input=text,
        capture_output=True, text=True, encoding="utf-8",
    )
    if ok and result.returncode:
        raise AssertionError(f"{command}\n{result.stdout}\n{result.stderr}")
    return result


class Site(unittest.TestCase):
    """Tests run in name order and build on each other, like an event does."""

    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.env = Path(cls.folder.name) / "test.env"
        cls.cli("init")
        cls.change_settings(
            MODE="online", HTTP_PORT="18080", HTTPS_PORT="18443",
            MAIL_SERVER="mail", MAIL_PORT="1025", MAIL_USEAUTH="false",
            MAIL_TLS="false", MAILFROM_ADDR="dfctf@example.org",
        )
        cls.compose("down", "-v", "--remove-orphans")
        cls.addClassCleanup(cls.compose, "down", "-v", "--remove-orphans")
        cls.cli("up")
        cls.admin = Browser(SITE)
        assert cls.admin.login("organizer", cls.settings()["ADMIN_PASSWORD"])

    @classmethod
    def cli(cls, *args, ok=True):
        return run(sys.executable, "scripts/dfctfd.py", "--env-file", cls.env, *args, ok=ok)

    @classmethod
    def compose(cls, *args, ok=True):
        return run("docker", "compose", "--env-file", cls.env, *args, ok=ok)

    @classmethod
    def settings(cls):
        lines = cls.env.read_text(encoding="utf-8").splitlines()
        return dict(line.split("=", 1) for line in lines if line and line[0] != "#")

    @classmethod
    def change_settings(cls, **values):
        text = cls.env.read_text(encoding="utf-8")
        for name, value in values.items():
            text = re.sub(f"(?m)^{name}=.*$", f"{name}={value}", text)
        cls.env.write_text(text, encoding="utf-8")

    def make_accounts(self, rows):
        source = Path(self.folder.name) / "players.csv"
        source.write_text("name,email,team\n" + "\n".join(rows), encoding="utf-8-sig")
        result = self.cli("accounts", source, ok=False)
        if result.returncode:
            return result.stderr
        path = Path(re.search(r"Passwords are in (.*)", result.stdout).group(1))
        self.addCleanup(path.unlink)
        with open(path, encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    def test_01_init_never_overwrites(self):
        before = self.env.read_text(encoding="utf-8")
        result = self.cli("init", ok=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.env.read_text(encoding="utf-8"), before)
        self.assertNotIn("=generate", before)
        settings = self.settings()
        self.assertEqual(len({settings[n] for n in ("SECRET_KEY", "DB_PASSWORD",
                                                    "DB_ROOT_PASSWORD", "ADMIN_PASSWORD")}), 4)

    def test_02_only_the_proxy_is_reachable(self):
        rows = self.compose("ps", "--format", "json").stdout.splitlines()
        published = {
            row["Service"]: {p["URL"] for p in row["Publishers"] or [] if p["PublishedPort"]}
            for row in map(json.loads, rows)
        }
        published.pop("mail")
        self.assertEqual(published.pop("proxy"), {"127.0.0.1"})
        self.assertEqual(published, {"ctfd": set(), "db": set(), "cache": set()})

    def test_03_setup_page_is_closed(self):
        self.assertEqual(Browser(SITE).get("/setup").status, 403)

    def test_04_visitors_must_sign_in(self):
        for path in ("/challenges", "/scoreboard", "/users", "/teams"):
            self.assertIn("/login", Browser(SITE).get(path).url, path)
        json_request = {"Content-Type": "application/json"}
        for path in ("/api/v1/challenges", "/api/v1/scoreboard", "/api/v1/users"):
            self.assertEqual(Browser(SITE).get(path, headers=json_request).status, 403, path)

    def test_05_pages_use_no_outside_servers(self):
        for path in ("/", "/rules", "/login", "/register", "/challenges", "/scoreboard"):
            page = self.admin.get(path) if path != "/register" else Browser(SITE).get(path)
            self.assertEqual(page.status, 200, path)
            self.assertIn("/dfctf/dfctf.css", page.text)
            loaded = re.findall(r'<(?:script|img|iframe|source)[^>]+src="([^"]+)"', page.text)
            loaded += re.findall(r'<link[^>]+href="([^"]+)"', page.text)
            outside = [u for u in loaded if u.startswith(("http", "//")) and not u.startswith(SITE)]
            self.assertEqual(outside, [], path)
        css = self.admin.get("/dfctf/dfctf.css").text
        self.assertNotIn("http", css)
        self.assertEqual(self.admin.get("/dfctf/fonts/geist.woff2").status, 200)

    def test_06_session_cookie_is_https_only(self):
        self.assertIn("Secure", Browser(SITE).get("/login").headers["Set-Cookie"])

    def test_07_registration_needs_code_and_allowed_email(self):
        code = self.settings()["REGISTRATION_CODE"]

        def register(name, email, code):
            browser = Browser(SITE)
            return browser, browser.form("/register", name=name, email=email,
                                         password="correct horse", registration_code=code)

        self.assertIn("registration code", register("nocode", "a@up.edu.ph", "bad")[1].text)
        self.assertIn("allowed", register("outsider", "a@example.org", code)[1].text)
        player, reply = register("isko", "isko@up.edu.ph", code)
        self.assertIn("/confirm", reply.url)
        self.assertIn("/confirm", player.get("/challenges").url)

        for _ in range(20):
            with urllib.request.urlopen("http://127.0.0.1:18025/api/v1/messages") as reply:
                messages = json.load(reply)["messages"]
            if messages:
                break
            time.sleep(0.5)
        with urllib.request.urlopen(
            f"http://127.0.0.1:18025/api/v1/message/{messages[0]['ID']}"
        ) as reply:
            link = re.search(r"https://\S+/confirm/\S+", json.load(reply)["Text"]).group()
        self.assertTrue(link.startswith(SITE), link)
        player.get(link)
        self.assertNotIn("/confirm", player.get("/challenges").url)

    def test_08_bad_account_lists_change_nothing(self):
        error = self.make_accounts([f"p{n},p{n}@example.org,Big" for n in range(5)])
        self.assertIn("The limit is 4", error)
        error = self.make_accounts(["same,one@example.org,", "same,two@example.org,"])
        self.assertIn("already used", error)
        self.assertEqual(self.admin.api("/users?q=p0&field=name").json()["data"], [])

    def test_09_a_full_room_can_sign_in_and_play(self):
        challenge = self.admin.api("/challenges", {
            "name": "Warmup", "category": "General skills", "description": "Hi",
            "value": 100, "type": "standard", "state": "visible"}).json()["data"]["id"]
        self.admin.api("/flags", {"challenge_id": challenge, "type": "static",
                                  "content": "dfCTF{warmup}"})
        players = self.make_accounts(
            [f"player{n},player{n}@example.org,Team {n // 4}" for n in range(PLAYERS)]
        )
        self.assertEqual(len(players), PLAYERS)

        def play(player):
            browser = Browser(SITE)
            started = time.monotonic()
            if not browser.login(player["name"], player["password"]):
                return "login failed", 0
            seconds = time.monotonic() - started
            attempt = {"challenge_id": challenge, "submission": "wrong"}
            wrong = browser.api("/challenges/attempt", attempt).json()["data"]["status"]
            attempt["submission"] = "dfCTF{warmup}"
            right = browser.api("/challenges/attempt", attempt).json()["data"]["status"]
            return (wrong, right), seconds

        with ThreadPoolExecutor(PLAYERS) as pool:
            results = list(pool.map(play, players))
        print(f"\n  slowest of {PLAYERS} sign-ins at once: {max(s for _, s in results):.1f}s")
        outcomes = [outcome for outcome, _ in results]
        # Once a teammate has solved it, CTFd answers "already_solved" to any flag.
        self.assertEqual(set(outcomes) - {("incorrect", "correct"),
                                          ("incorrect", "already_solved"),
                                          ("already_solved", "already_solved")}, set())
        type(self).teams = {p["team"] for p in players}
        self.assertEqual([right for _, right in outcomes].count("correct"), len(self.teams))
        type(self).player = players[0]
        type(self).passwords = {p["name"]: p["password"] for p in players}
        type(self).challenge = challenge

    def test_09b_one_account_cannot_be_guessed_quickly(self):
        browser = Browser(SITE)
        form = {"name": "Player1", "password": "guess", "nonce": browser.nonce("/login")}
        # A made-up address in this header must not earn extra guesses.
        statuses = [
            browser.request("/login", urllib.parse.urlencode(form).encode(),
                            {"X-Forwarded-For": f"203.0.113.{n}"}).status
            for n in range(12)
        ]
        self.assertIn(429, statuses)
        self.assertTrue(Browser(SITE).login("player2", self.passwords["player2"]))

    def test_09c_theme_pages_have_what_they_need(self):
        login = Browser(SITE)
        self.assertTrue(login.login("player0", self.passwords["player0"]))
        team = login.api("/teams/me").json()["data"]
        for path, marker in (
            ("/", "dfctf.js"), ("/scoreboard", "Top players"), ("/team", "Invite a teammate"),
            (f"/teams/{team['id']}", "df-account-chart"), ("/user", "Edit profile"),
            (f"/users/{team['members'][0]}", "Plays for"),
        ):
            page = login.get(path)
            self.assertEqual(page.status, 200, path)
            self.assertIn(marker, page.text, path)
            for script in re.findall(r'<script[^>]+src="([^"]+)"', page.text):
                self.assertTrue(script.startswith("/"), script)
                self.assertEqual(login.get(script).status, 200, script)
        self.assertNotIn("/themes/dfctf/static/dfctf/", login.get("/challenges").text)

        self.assertEqual(login.get(f"/teams/{team['id']}?error=x").status, 200)

        # Not player1: the test before this one just used up its sign-in attempts.
        teammate = Browser(SITE)
        self.assertTrue(teammate.login("player3", self.passwords["player3"]))
        self.assertNotIn("Disband Team</button>", teammate.get("/team").text)

        # The Top players tab adds these two replies together.
        members = [m for t in login.api("/scoreboard").json()["data"] for m in t["members"]]
        details = login.api("/scoreboard/top/50").json()["data"].values()
        solves = [s for t in details for s in t["solves"]]
        self.assertEqual(len(solves), len(self.teams))
        self.assertEqual({m["id"]: m["score"] for m in members if m["score"]},
                         {s["user_id"]: s["value"] for s in solves})

    def test_10_data_survives_recreating_the_containers(self):
        self.compose("down")
        self.cli("up")
        self.assertTrue(Browser(SITE).login("player0", self.player["password"]))

    def test_11_backup_restores_into_an_empty_site(self):
        result = self.cli("backup")
        backup = Path(re.search(r"Saved (.*)", result.stdout).group(1))
        self.addCleanup(backup.unlink)
        self.assertNotEqual(self.cli("restore", backup, ok=False).returncode, 0)

        self.compose("down", "-v")
        self.cli("restore", backup, "--yes")
        player = Browser(SITE)
        self.assertTrue(player.login("player0", self.player["password"]))
        solved = {c["id"]: c["solved_by_me"] for c in player.api("/challenges").json()["data"]}
        self.assertTrue(solved[self.challenge])

    def test_11b_interrupted_setup_is_finished_by_the_next_start(self):
        # Local mode, so anything left open shows up as a registration form.
        self.change_settings(MODE="local")
        interrupt = (
            "from CTFd import create_app\n"
            "with create_app().app_context():\n"
            "    from CTFd.models import Admins, db\n"
            "    from CTFd.utils import set_config\n"
            "    set_config('registration_visibility', 'public')\n"
            "    set_config('registration_code', None)\n"
            "    set_config('dfctfd_setup_unfinished', True)\n"
        )
        lose_admin = "    db.session.delete(Admins.query.one())\n    db.session.commit()\n"
        for name, code in (("open", interrupt), ("no admin", interrupt + lose_admin)):
            with self.subTest(name):
                self.compose("exec", "-T", "ctfd", "python", "-c", code)
                self.assertIn('name="password"', Browser(SITE).get("/register").text)
                refused = self.cli("configure", ok=False)
                self.assertNotEqual(refused.returncode, 0)
                self.cli("up")
                self.assertNotIn('name="password"', Browser(SITE).get("/register").text)
        self.assertIn("Already set up", self.cli("up").stderr)
        type(self).admin = Browser(SITE)
        self.assertTrue(self.admin.login("organizer", self.settings()["ADMIN_PASSWORD"]))
        self.change_settings(MODE="online")
        self.cli("configure")

    def test_12_damaged_backup_is_refused(self):
        broken = Path(self.folder.name) / "broken.zip"
        broken.write_bytes(b"not a zip")
        self.assertIn("cannot be read", self.cli("restore", broken, "--yes", ok=False).stderr)
        self.assertTrue(Browser(SITE).login("player0", self.player["password"]))

    def test_13_local_mode_closes_registration(self):
        self.change_settings(MODE="local")
        self.cli("configure")
        self.assertNotIn('name="password"', Browser(SITE).get("/register").text)
        self.assertTrue(Browser(SITE).login("player0", self.player["password"]))


if __name__ == "__main__":
    unittest.main()
