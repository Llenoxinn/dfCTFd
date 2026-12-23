#!/usr/bin/env python3
"""Run a dfCTF event site. Needs Python 3.10+ and Docker, nothing else.

    python scripts/dfctfd.py init                 create .env with random secrets
    python scripts/dfctfd.py up                   start the site (first run also sets it up)
    python scripts/dfctfd.py configure            apply MODE and registration changes from .env
    python scripts/dfctfd.py accounts players.csv create accounts and teams from a list
    python scripts/dfctfd.py backup               save everything to backups/
    python scripts/dfctfd.py restore FILE --yes   replace everything with a backup
"""

import argparse
import csv
import json
import os
import secrets
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Failure(Exception):
    """A problem the organizer can act on."""


def write_private(path, text):
    """Create a new file only its owner can read. Never overwrites."""
    path.parent.mkdir(exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with open(descriptor, "w", encoding="utf-8", newline="") as target:
        target.write(text)


def fill_secrets(template):
    """Replace each 'generate' value with its own random one."""
    lines = []
    for line in template.splitlines():
        if line.endswith("=generate"):
            size = 6 if line.startswith("REGISTRATION_CODE=") else 24
            line = line.removesuffix("generate") + secrets.token_hex(size)
        lines.append(line)
    return "\n".join(lines) + "\n"


class Site:
    def __init__(self, env_file):
        self.env_file = env_file

    def compose(self, *args, **options):
        if not self.env_file.exists():
            raise Failure(f"{self.env_file} does not exist. Run: python scripts/dfctfd.py init")
        command = ["docker", "compose", "--env-file", str(self.env_file), *args]
        try:
            result = subprocess.run(command, cwd=ROOT, text=True, encoding="utf-8", **options)
        except FileNotFoundError:
            raise Failure("Docker is not installed, or this terminal was opened before it was.")
        if result.returncode:
            raise Failure(f"This step failed: docker compose {' '.join(args[:3])}")
        return result.stdout

    def task(self, *args, **options):
        """Run scripts/container/tasks.py inside the CTFd container."""
        return self.compose(
            "exec", "-T", "-e", "PYTHONPATH=/opt/CTFd",
            "ctfd", "python", "/opt/dfctfd/tasks.py", *args, **options,
        )

    def init(self):
        template = (ROOT / ".env.example").read_text(encoding="utf-8")
        try:
            write_private(self.env_file, fill_secrets(template))
        except FileExistsError:
            raise Failure(f"{self.env_file} already exists, so nothing was changed.")
        print(f"Created {self.env_file}. Your admin password and registration code are inside.")

    def up(self):
        # Nothing is reachable from outside until setup is finished.
        self.compose("up", "-d", "--wait", "ctfd")
        self.task("setup")
        self.compose("up", "-d", "--wait")
        print("The site is running.")

    def configure(self):
        self.compose("up", "-d", "--wait", "ctfd")
        self.task("configure")
        self.compose("up", "-d", "--wait")

    def accounts(self, source):
        # utf-8-sig also accepts the invisible marker Excel adds.
        with open(source, encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle))
        created = json.loads(
            self.task("accounts", input=json.dumps(rows), stdout=subprocess.PIPE)
        )
        target = ROOT / "accounts" / f"credentials-{timestamp()}.csv"
        with_header = [dict(zip(created[0], created[0])), *created]
        write_private(target, "".join(csv_line(row.values()) for row in with_header))
        print(f"Created {len(created)} accounts. Passwords are in {target}")

    def backup(self):
        target = ROOT / "backups" / f"dfctfd-{timestamp()}.zip"
        target.parent.mkdir(mode=0o700, exist_ok=True)
        inside = f"/tmp/{target.name}"
        try:
            self.compose("exec", "-T", "ctfd", "python", "manage.py", "export_ctf", inside,
                         stdout=subprocess.DEVNULL)
            self.compose("cp", f"ctfd:{inside}", str(target), stderr=subprocess.DEVNULL)
        finally:
            self.compose("exec", "-T", "ctfd", "rm", "-f", inside)
        check_backup(target)
        target.chmod(0o600)
        print(f"Saved {target}")
        return target

    def restore(self, source, confirmed):
        check_backup(source)
        if not confirmed:
            raise Failure("Restoring replaces every account, challenge and score. "
                          "Add --yes to continue.")
        self.compose("up", "-d", "--wait", "ctfd")
        if json.loads(self.task("status", stdout=subprocess.PIPE))["setup"]:
            print("Saving the current site first.")
            self.backup()
        self.compose("stop", "proxy")
        inside = "/tmp/restore.zip"
        self.compose("cp", str(source), f"ctfd:{inside}", stderr=subprocess.DEVNULL)
        try:
            self.task("restore", inside)
        except Failure:
            raise Failure("The restore failed and the site is closed to players. "
                          "Restore another backup, or see docs/guides/backup-and-restore.md")
        finally:
            self.compose("exec", "-T", "--user", "root", "ctfd", "rm", "-f", inside)
        self.compose("restart", "ctfd")
        self.compose("up", "-d", "--wait")
        print("Restored. Sign in with the accounts from the backup.")


def timestamp():
    return datetime.now().strftime("%Y%m%d-%H%M%S-%f")


def csv_line(values):
    return ",".join('"' + str(value).replace('"', '""') + '"' for value in values) + "\r\n"


def check_backup(path):
    try:
        with zipfile.ZipFile(path) as archive:
            broken = archive.testzip()
            complete = "db/users.json" in archive.namelist()
    except (OSError, zipfile.BadZipFile) as error:
        raise Failure(f"{path} cannot be read as a backup: {error}")
    if broken or not complete:
        raise Failure(f"{path} is damaged or is not a CTFd backup.")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--env-file", type=Path, default=ROOT / ".env", help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")
    for name in ("init", "up", "configure", "backup"):
        commands.add_parser(name)
    commands.add_parser("accounts").add_argument("file", type=Path)
    restore = commands.add_parser("restore")
    restore.add_argument("file", type=Path)
    restore.add_argument("--yes", action="store_true")
    options = parser.parse_args()

    site = Site(options.env_file.resolve())
    try:
        if options.command == "accounts":
            site.accounts(options.file)
        elif options.command == "restore":
            site.restore(options.file.resolve(), options.yes)
        else:
            getattr(site, options.command)()
    except (Failure, OSError) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
