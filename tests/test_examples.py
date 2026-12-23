"""Builds the sample challenges and solves each one the way a player would."""

import re
import subprocess
import sys
import unittest
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"
COMPOSE = ["docker", "compose", "-p", "dfctfd-examples-test"]


def run(*command):
    result = subprocess.run(command, cwd=EXAMPLES, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise AssertionError(f"{command}\n{result.stdout}\n{result.stderr}")
    return result.stdout


class Examples(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(run, *COMPOSE, "down", "-v")
        run(*COMPOSE, "up", "-d", "--build", "--wait")

    def test_every_sample_can_be_solved(self):
        for folder in sorted(path.parent for path in EXAMPLES.glob("*/challenge.yml")):
            with self.subTest(folder.name):
                flag = re.search(r"dfCTF\{.*\}", (folder / "challenge.yml").read_text()).group()
                self.assertEqual(run(sys.executable, str(folder / "solve.py")).strip(), flag)

    def test_challenges_are_cut_off(self):
        probe = (
            "import socket\n"
            "for host in (('1.1.1.1', 443), ('guest-list', 9001), ('host.docker.internal', 8001)):\n"
            "    try: socket.create_connection(host, 3); print('reached', host)\n"
            "    except OSError: pass\n"
            "try: open('/app/x', 'w'); print('wrote')\n"
            "except OSError: pass\n"
        )
        self.assertEqual(run(*COMPOSE, "exec", "-T", "staff-door", "python", "-c", probe), "")


if __name__ == "__main__":
    unittest.main()
