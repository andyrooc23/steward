"""Mac-local first slice; not a remotely accessible or authenticated deployment."""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator
from starlette.middleware.trustedhost import TrustedHostMiddleware

from backend.app.tasks import TaskStore
from backend.app.groceries import GroceryStore

ROOT = Path(__file__).resolve().parents[2]
STATIC = Path(__file__).resolve().parent / "static"


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=200)

    @field_validator("title", mode="before")
    @classmethod
    def trim_title(cls, value):
        return value.strip() if isinstance(value, str) else value


class TaskCompletion(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    completed: bool
    version: int = Field(ge=1)


class Task(BaseModel):
    id: UUID
    title: str
    completed_at: str | None
    version: int
    created_at: str
    updated_at: str


class GroceryCreate(TaskCreate):
    quantity: str | None = Field(default=None, max_length=100)

    @field_validator("quantity", mode="before")
    @classmethod
    def trim_quantity(cls, value):
        return (value.strip() or None) if isinstance(value, str) else value


class GroceryItem(Task):
    quantity: str | None


def create_app(database_path: Path | None = None):
    path = database_path or Path(os.environ.get(
        "STEWARD_DATABASE_PATH", str(ROOT / "data" / "steward.sqlite3")
    ))
    store = TaskStore(path)
    groceries = GroceryStore(path)

    @asynccontextmanager
    async def lifespan(app):
        store.initialize()
        yield

    app = FastAPI(title="Steward", lifespan=lifespan, docs_url=None, redoc_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])

    @app.middleware("http")
    async def local_browser_boundary(request: Request, call_next):
        # Block browser cross-site writes and DNS rebinding. No permissive CORS.
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            if request.headers.get("sec-fetch-site") == "cross-site":
                return JSONResponse({"detail": "Cross-site request rejected"}, status_code=403)
            origin = request.headers.get("origin")
            expected = f"{request.url.scheme}://{request.headers.get('host', '')}"
            if origin and origin != expected:
                return JSONResponse({"detail": "Origin rejected"}, status_code=403)
            if request.headers.get("x-steward-client") != "local-web":
                return JSONResponse({"detail": "Client header required"}, status_code=403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "connect-src 'self'; img-src 'self'; object-src 'none'; "
            "base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
        )
        return response

    @app.get("/", include_in_schema=False)
    def index():
        return FileResponse(STATIC / "index.html")

    @app.get("/api/v1/tasks", response_model=list[Task])
    def list_tasks():
        return store.list()

    @app.post("/api/v1/tasks", status_code=201, response_model=Task)
    def create_task(body: TaskCreate):
        return store.create(body.title)

    @app.patch("/api/v1/tasks/{task_id}", response_model=Task)
    def complete_task(task_id: UUID, body: TaskCompletion):
        try:
            return store.complete(str(task_id), body.completed, body.version)
        except KeyError:
            raise HTTPException(404, "Task not found") from None
        except ValueError as error:
            raise HTTPException(409, str(error)) from None

    @app.get("/api/v1/groceries", response_model=list[GroceryItem])
    def list_groceries():
        return groceries.list()

    @app.post("/api/v1/groceries", status_code=201, response_model=GroceryItem)
    def create_grocery(body: GroceryCreate):
        return groceries.create(body.title, body.quantity)

    @app.patch("/api/v1/groceries/{item_id}", response_model=GroceryItem)
    def complete_grocery(item_id: UUID, body: TaskCompletion):
        try:
            return groceries.complete(str(item_id), body.completed, body.version)
        except KeyError:
            raise HTTPException(404, "Grocery item not found") from None
        except ValueError as error:
            raise HTTPException(409, str(error)) from None

    app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app


app = create_app()
