"""PostgreSQL for containers; explicit SQLite adapter for offline tests only."""
import os
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Store:
    def __init__(self):
        self.sqlite = os.environ.get("DB_BACKEND", "postgres") == "sqlite"
        if os.environ.get("DB_BACKEND", "postgres") not in ("postgres", "sqlite"):
            raise ValueError("unsupported DB_BACKEND")
        self.path = os.environ.get("SQLITE_PATH", ":memory:")
        if self.sqlite and self.path == ":memory:":
            raise ValueError("SQLite requires an explicit persistent test file")

    @contextmanager
    def connection(self):
        if self.sqlite:
            db = sqlite3.connect(self.path, timeout=2)
        else:
            import psycopg
            # No credentials are placed in URLs or logged on failure.
            password = Path(os.environ["DB_PASSWORD_FILE"]).read_text().strip()
            db = psycopg.connect(host=os.environ.get("DB_HOST", "postgres"),
                                  port=int(os.environ.get("DB_PORT", "5432")),
                                  dbname=os.environ.get("DB_NAME", "appdb"),
                                  user=os.environ.get("DB_USER", "appuser"),
                                  password=password, connect_timeout=2,
                                  options="-c statement_timeout=2000 -c lock_timeout=2000")
        try:
            with db:
                yield db
        finally:
            db.close()

    def initialize(self):
        # Idempotent schema creation, never a drop/reset on application start.
        with self.connection() as db:
            if not self.sqlite:
                # Serialize first boot when both application replicas start together.
                db.execute("SELECT pg_advisory_xact_lock(808001)")
            db.execute("CREATE TABLE IF NOT EXISTS records (id TEXT PRIMARY KEY, value TEXT NOT NULL)")

    def ready(self):
        with self.connection() as db:
            db.execute("SELECT id FROM records LIMIT 1").fetchall()

    @staticmethod
    def key(key):
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key):
            raise ValueError("invalid record identifier")
        return key

    def get(self, key):
        self.key(key)
        with self.connection() as db:
            row = db.execute("SELECT value FROM records WHERE id = " + ("?" if self.sqlite else "%s"), (key,)).fetchone()
        return None if row is None else row[0]

    def put(self, key, value):
        self.key(key)
        marker = "?" if self.sqlite else "%s"
        with self.connection() as db:
            db.execute(f"INSERT INTO records (id, value) VALUES ({marker}, {marker}) "
                       "ON CONFLICT(id) DO UPDATE SET value=excluded.value", (key, value))

    def seed_if_missing(self, key, value):
        self.key(key)
        marker = "?" if self.sqlite else "%s"
        with self.connection() as db:
            db.execute(f"INSERT INTO records (id, value) VALUES ({marker}, {marker}) "
                       "ON CONFLICT(id) DO NOTHING", (key, value))
