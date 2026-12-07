"""Local task persistence. Connections belong to one operation, never to a thread pool."""

from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from backend.app.database import Database


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class TaskStore:
    def __init__(self, path: Path):
        self.database = Database(path)

    def connect(self):
        return self.database.connect()

    def initialize(self):
        self.database.initialize()

    def list(self):
        with closing(self.connect()) as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM tasks ORDER BY created_at DESC, id DESC"
            )]

    def create(self, title: str):
        task_id, timestamp = str(uuid4()), now()
        with closing(self.connect()) as db, db:
            db.execute(
                "INSERT INTO tasks (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
                (task_id, title, timestamp, timestamp),
            )
            return dict(db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone())

    def complete(self, task_id: str, completed: bool, version: int):
        with closing(self.connect()) as db, db:
            result = db.execute(
                """UPDATE tasks SET completed_at = ?, updated_at = ?, version = version + 1
                   WHERE id = ? AND version = ?""",
                (now() if completed else None, now(), task_id, version),
            )
            if result.rowcount == 0:
                if db.execute("SELECT 1 FROM tasks WHERE id = ?", (task_id,)).fetchone():
                    raise ValueError("Task changed; refresh and try again")
                raise KeyError(task_id)
            return dict(db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone())
