"""Usage: python solve.py"""

import base64
import re
from pathlib import Path

log = (Path(__file__).parent / "files/access.log").read_text()
# The parts arrive out of order. Sort by number, join, then decode.
parts = sorted((int(n), text) for n, text in re.findall(r"/sync\?part=(\d+)&d=(\S+)", log))
print(base64.b64decode("".join(text for _, text in parts)).decode())
