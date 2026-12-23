"""Runs while the image is built. The admin password is random and never shown."""

import secrets
import sqlite3

database = sqlite3.connect("/app/staff.db")
database.execute("CREATE TABLE staff (name TEXT, password TEXT, note TEXT)")
database.execute(
    "INSERT INTO staff VALUES ('admin', ?, 'dfCTF{sample_quotes_open_doors}')",
    (secrets.token_hex(16),),
)
database.commit()
