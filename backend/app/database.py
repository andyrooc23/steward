"""Versioned local schema shared by tasks and groceries."""

import sqlite3
from contextlib import closing
from pathlib import Path


class Database:
    def __init__(self, path: Path):
        self.path = path

    def connect(self):
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            # Serialize schema upgrades and roll back the whole upgrade on failure.
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > 2:
                raise RuntimeError("Database schema is newer than this application")
            if version == 0:
                db.execute("""CREATE TABLE tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 200),
                    completed_at TEXT,
                    version INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )""")
                db.execute("PRAGMA user_version = 1")
            if version < 2:
                db.execute("""CREATE TABLE grocery_items (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL CHECK(length(title) BETWEEN 1 AND 200),
                    quantity TEXT CHECK(quantity IS NULL OR length(quantity) BETWEEN 1 AND 100),
                    completed_at TEXT,
                    version INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )""")
                db.execute("PRAGMA user_version = 2")
