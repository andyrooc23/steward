import sqlite3
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app

HEADERS = {"X-Steward-Client": "local-web"}


def test_groceries_persist_and_stay_separate_from_tasks(tmp_path):
    path = tmp_path / "steward.sqlite3"
    with TestClient(create_app(path), base_url="http://localhost") as client:
        task = client.post("/api/v1/tasks", json={"title": "Plan dinner"}, headers=HEADERS).json()
        response = client.post("/api/v1/groceries", json={"title": " Milk ", "quantity": " 2 cartons "}, headers=HEADERS)
        assert response.status_code == 201
        item = response.json()
        assert item["title"] == "Milk"
        assert item["quantity"] == "2 cartons"
        bought = client.patch(f"/api/v1/groceries/{item['id']}", json={"completed": True, "version": 1}, headers=HEADERS)
        assert bought.status_code == 200
        assert bought.json()["completed_at"] is not None
        assert client.get("/api/v1/tasks").json() == [task]
        assert client.patch(f"/api/v1/groceries/{task['id']}", json={"completed": True, "version": 1}, headers=HEADERS).status_code == 404
        assert client.patch(f"/api/v1/tasks/{item['id']}", json={"completed": True, "version": 1}, headers=HEADERS).status_code == 404
    with TestClient(create_app(path), base_url="http://localhost") as client:
        assert client.get("/api/v1/groceries").json() == [bought.json()]
        assert client.patch(f"/api/v1/groceries/{item['id']}", json={"completed": False, "version": 1}, headers=HEADERS).status_code == 409
        reopened = client.patch(f"/api/v1/groceries/{item['id']}", json={"completed": False, "version": 2}, headers=HEADERS)
        assert reopened.status_code == 200
        assert reopened.json()["completed_at"] is None


@pytest.mark.parametrize("body, status", [
    ({"title": ""}, 422),
    ({"title": "   "}, 422),
    ({"title": "x" * 201}, 422),
    ({"title": "Milk", "quantity": "x" * 101}, 422),
    ({"title": "Milk", "quantity": 2}, 422),
    ({"title": "Milk", "quantity": "  "}, 201),
    ({"title": "Milk"}, 201),
])
def test_validation(tmp_path, body, status):
    with TestClient(create_app(tmp_path / "test.sqlite3"), base_url="http://localhost") as client:
        response = client.post("/api/v1/groceries", json=body, headers=HEADERS)
        assert response.status_code == status
        if status == 201:
            assert response.json()["quantity"] is None


def test_grocery_request_boundary_and_missing_record(tmp_path):
    with TestClient(create_app(tmp_path / "test.sqlite3"), base_url="http://localhost") as client:
        for headers in [{}, {**HEADERS, "Origin": "https://untrusted.example"}]:
            assert client.post("/api/v1/groceries", json={"title": "Milk"}, headers=headers).status_code == 403
        assert client.patch(f"/api/v1/groceries/{uuid4()}", json={"completed": True, "version": 1}, headers=HEADERS).status_code == 404


def test_upgrade_existing_v1_database_preserves_tasks(tmp_path):
    path = tmp_path / "old.sqlite3"
    task_id = str(uuid4())
    with sqlite3.connect(path) as db:
        db.execute("""CREATE TABLE tasks (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, completed_at TEXT,
            version INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        )""")
        db.execute("INSERT INTO tasks VALUES (?, 'Existing task', NULL, 1, '2026-12-06', '2026-12-06')", (task_id,))
        db.execute("PRAGMA user_version = 1")
    with TestClient(create_app(path), base_url="http://localhost") as client:
        assert client.get("/api/v1/tasks").json()[0]["id"] == task_id
        assert client.get("/api/v1/groceries").json() == []
        assert client.post("/api/v1/groceries", json={"title": "Bread"}, headers=HEADERS).status_code == 201
    with sqlite3.connect(path) as db:
        assert db.execute("PRAGMA user_version").fetchone()[0] == 2
