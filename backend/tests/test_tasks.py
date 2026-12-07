from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app

HEADERS = {"X-Steward-Client": "local-web"}


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "tasks.sqlite3"), base_url="http://localhost") as client:
        yield client


def test_task_survives_restart_and_can_be_completed_and_reopened(tmp_path):
    path = tmp_path / "tasks.sqlite3"
    with TestClient(create_app(path), base_url="http://localhost") as client:
        response = client.post("/api/v1/tasks", json={"title": "  Buy groceries  "}, headers=HEADERS)
        assert response.status_code == 201
        task = response.json()
        assert task["title"] == "Buy groceries"
    with TestClient(create_app(path), base_url="http://localhost") as client:
        assert client.get("/api/v1/tasks").json() == [task]
        response = client.patch(f"/api/v1/tasks/{task['id']}", json={"completed": True, "version": 1}, headers=HEADERS)
        assert response.status_code == 200
        assert response.json()["completed_at"] is not None
        stale = client.patch(f"/api/v1/tasks/{task['id']}", json={"completed": False, "version": 1}, headers=HEADERS)
        assert stale.status_code == 409
        reopened = client.patch(f"/api/v1/tasks/{task['id']}", json={"completed": False, "version": 2}, headers=HEADERS)
        assert reopened.status_code == 200
        assert reopened.json()["completed_at"] is None
        assert reopened.json()["version"] == 3


@pytest.mark.parametrize("title", ["", "   ", "x" * 201])
def test_invalid_title_rejected(client, title):
    assert client.post("/api/v1/tasks", json={"title": title}, headers=HEADERS).status_code == 422
    assert client.get("/api/v1/tasks").json() == []


def test_browser_boundary(client):
    assert client.post("/api/v1/tasks", json={"title": "blocked"}).status_code == 403
    for headers in [
        {**HEADERS, "Origin": "https://untrusted.example"},
        {**HEADERS, "Sec-Fetch-Site": "cross-site"},
    ]:
        assert client.post("/api/v1/tasks", json={"title": "blocked"}, headers=headers).status_code == 403
    assert client.get("/api/v1/tasks", headers={"Host": "untrusted.example"}).status_code == 400
    assert client.post("/api/v1/tasks", json={"title": "allowed"}, headers={**HEADERS, "Origin": "http://localhost"}).status_code == 201


def test_missing_and_invalid_updates(client):
    assert client.patch(f"/api/v1/tasks/{uuid4()}", json={"completed": True, "version": 1}, headers=HEADERS).status_code == 404
    assert client.patch(f"/api/v1/tasks/{uuid4()}", json={"completed": "yes", "version": 1}, headers=HEADERS).status_code == 422


def test_ui_and_local_assets(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "A little less to remember" in response.text
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/style.css").status_code == 200
