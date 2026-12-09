"""
Moduł uwierzytelniania.
AuthManager przechowuje konta w lokalnej bazie SQLite (users.db), hasła są
hashowane przy użyciu bcrypt. Moduł umożliwia rejestrację, logowanie i wylogowywanie użytkowników.
"""

import hashlib
import hmac
import os
import re
import sqlite3
import datetime

ITERATIONS = 200_000
USERNAME_RE = re.compile(r"^[A-Za-z0-9_ĄąĆćĘęŁłŃńÓóŚśŹźŻż]{3,12}$")
MIN_PASSWORD_LEN = 6

class AuthManager:
    def __init__(self, db_path="users.db"):
        self.db_path = db_path
        self._init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _init_db(self):
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    salt BLOB NOT NULL,
                    pw_hash BLOB NOT NULL,
                    created_at TEXT NOT NULL)"""
            )

    @staticmethod
    def _hash(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)

    def register(self, username, password):
        """Zwraca (ok: bool, komunikat: str)."""
        username = username.strip()
        if not USERNAME_RE.match(username):
            return False, "Login: 3-12 znaków (litery, cyfry, _)"
        if len(password) < MIN_PASSWORD_LEN:
            return False, f"Hasło musi mieć min. {MIN_PASSWORD_LEN} znaków"

        salt = os.urandom(16)
        pw_hash = self._hash(password, salt)
        try:
            with self._connect() as conn:
                conn.execute(
                    "INSERT INTO users (username, salt, pw_hash, created_at) VALUES (?, ?, ?, ?)",
                    (username, salt, pw_hash, datetime.datetime.now().isoformat(timespec="seconds")),
                )
        except sqlite3.IntegrityError:
            return False, "Taki login już istnieje"
        return True, "Konto utworzone!"

    def login(self, username, password):
        """Zwraca (ok: bool, komunikat_lub_nazwa: str). Przy sukcesie zwraca nazwę z bazy."""
        username = username.strip()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT username, salt, pw_hash FROM users WHERE username = ?",(username,)
            ).fetchone()

        if row is None:
            # Fałszywe hashowanie, żeby nie zdradzać czasem odpowiedzi czy login istnieje
            self._hash(password, b"0" * 16)
            return False, "Zły login lub hasło"

        db_name, salt, pw_hash = row
        if hmac.compare_digest(self._hash(password, salt), pw_hash):
            return True, db_name
        return False, "Zły login lub hasło"