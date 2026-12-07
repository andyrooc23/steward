"""One local grocery checklist with optional free-text quantities."""

from contextlib import closing
from pathlib import Path
from uuid import uuid4

from backend.app.database import Database
from backend.app.tasks import now


class GroceryStore:
    def __init__(self, path: Path):
        self.database = Database(path)

    def list(self):
        with closing(self.database.connect()) as db:
            return [dict(row) for row in db.execute(
                "SELECT * FROM grocery_items ORDER BY created_at DESC, id DESC"
            )]

    def create(self, title: str, quantity: str | None):
        item_id, timestamp = str(uuid4()), now()
        with closing(self.database.connect()) as db, db:
            db.execute(
                """INSERT INTO grocery_items (id, title, quantity, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (item_id, title, quantity, timestamp, timestamp),
            )
            return dict(db.execute("SELECT * FROM grocery_items WHERE id = ?", (item_id,)).fetchone())

    def complete(self, item_id: str, completed: bool, version: int):
        with closing(self.database.connect()) as db, db:
            result = db.execute(
                """UPDATE grocery_items SET completed_at = ?, updated_at = ?, version = version + 1
                   WHERE id = ? AND version = ?""",
                (now() if completed else None, now(), item_id, version),
            )
            if result.rowcount == 0:
                if db.execute("SELECT 1 FROM grocery_items WHERE id = ?", (item_id,)).fetchone():
                    raise ValueError("Grocery item changed; refresh and try again")
                raise KeyError(item_id)
            return dict(db.execute("SELECT * FROM grocery_items WHERE id = ?", (item_id,)).fetchone())
