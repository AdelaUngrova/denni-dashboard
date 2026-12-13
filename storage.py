import hashlib
import hmac
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, timedelta
from pathlib import Path

DB = Path(__file__).with_name("app.db")
TABLES = {"expenses", "time_entries", "tasks"}  # povolené tabulky


@contextmanager
def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            salt BLOB NOT NULL,
            pw_hash BLOB NOT NULL
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            note TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS time_entries (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            date TEXT NOT NULL,
            activity TEXT NOT NULL,
            minutes INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            date TEXT NOT NULL,
            text TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        );
        """)


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def register(username: str, password: str):
    """Vrátí user_id, nebo None, když jméno už existuje."""
    salt = os.urandom(16)
    try:
        with db() as c:
            cur = c.execute(
                "INSERT INTO users (username, salt, pw_hash) VALUES (?, ?, ?)",
                (username, salt, _hash(password, salt)),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return None


def login(username: str, password: str):
    """Vrátí user_id, nebo None při špatných údajích."""
    with db() as c:
        row = c.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if row and hmac.compare_digest(row["pw_hash"], _hash(password, row["salt"])):
        return row["id"]
    return None


# ---------- data vždy jen pro daného uživatele ----------
def todays(table: str, user_id: int):
    assert table in TABLES
    with db() as c:
        return c.execute(
            f"SELECT * FROM {table} WHERE user_id = ? AND date = ? ORDER BY id DESC",
            (user_id, date.today().isoformat()),
        ).fetchall()


def for_date(table: str, user_id: int, day: str):
    assert table in TABLES
    with db() as c:
        return c.execute(
            f"SELECT * FROM {table} WHERE user_id = ? AND date = ? ORDER BY id DESC",
            (user_id, day),
        ).fetchall()


def last_days(table: str, user_id: int, days: int = 7):
    assert table in TABLES
    start = (date.today() - timedelta(days=days - 1)).isoformat()
    with db() as c:
        return c.execute(
            f"SELECT * FROM {table} WHERE user_id = ? AND date >= ? ORDER BY date, id",
            (user_id, start),
        ).fetchall()


def add(table: str, user_id: int, day: str | None = None, **fields):
    assert table in TABLES
    fields.update(user_id=user_id, date=day or date.today().isoformat())
    cols = ", ".join(fields)
    marks = ", ".join("?" for _ in fields)
    with db() as c:
        c.execute(f"INSERT INTO {table} ({cols}) VALUES ({marks})", tuple(fields.values()))


def delete(table: str, user_id: int, row_id: int):
    assert table in TABLES
    with db() as c:  # user_id v podmínce = nikdo nesmaže cizí záznam
        c.execute(f"DELETE FROM {table} WHERE id = ? AND user_id = ?", (row_id, user_id))


def set_done(user_id: int, task_id: int, done: bool):
    with db() as c:
        c.execute(
            "UPDATE tasks SET done = ? WHERE id = ? AND user_id = ?",
            (int(done), task_id, user_id),
        )


def between(table: str, user_id: int, start: str, end: str):
    assert table in TABLES
    with db() as c:
        return c.execute(
            f"SELECT * FROM {table} WHERE user_id = ? AND date BETWEEN ? AND ? ORDER BY date, id",
            (user_id, start, end),
        ).fetchall()