"""Sample web challenge: a login page with a SQL injection."""

import html
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

PAGE = """<!doctype html><title>Staff door</title>
<h1>Staff door</h1><p>{message}</p>
<form method="post">
<label>Username <input name="username"></label>
<label>Password <input name="password" type="password"></label>
<button>Open</button></form>"""


def login(username, password):
    # Read-only, so one team cannot change the challenge for another.
    database = sqlite3.connect("file:/app/staff.db?mode=ro", uri=True)
    try:
        # The bug: player input becomes part of the query.
        query = f"SELECT name, note FROM staff WHERE name = '{username}' AND password = '{password}'"
        return database.execute(query).fetchone()
    finally:
        database.close()


class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def reply(self, message, status=200):
        body = PAGE.format(message=message).encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply("Sign in to continue.")

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if not 0 <= length <= 4096:
            return self.reply("Too long.", 413)
        form = parse_qs(self.rfile.read(length).decode(errors="replace"))
        try:
            row = login(form.get("username", [""])[0], form.get("password", [""])[0])
        except sqlite3.Error as error:
            return self.reply(f"Database error: {html.escape(str(error))}", 500)
        if row is None:
            return self.reply("Wrong username or password.", 403)
        self.reply(f"Welcome, {html.escape(str(row[0]))}. {html.escape(str(row[1]))}")


ThreadingHTTPServer(("", 8001), Handler).serve_forever()
