# Steward

A personal, self-hosted assistant that reduces the work of managing everyday life.

The [foundational brief](Steward_Project_Summary.md) describes the long-term vision. The [development plan](docs/development-plan.md) translates it into requirements, proposed architecture, contracts, and small delivery milestones.

## Current status

A local task and grocery-list application is implemented: add tasks or grocery items, check them off or reopen them, and retain them across restarts. Grocery items support optional quantities such as `2 cartons` or `500 g`. Use the Tasks and Groceries buttons to switch lists. It uses FastAPI, SQLite, and a small browser interface. Authentication, integrations, and remote deployment are not implemented.

## Run on your Mac

From the repository root, using `uv` and Python 3.11 or newer:

```sh
uv sync --locked --python 3.11
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Open [Steward](http://127.0.0.1:8000). Keep the terminal running; press Control-C to stop. Repeat the second command to restart. No model, API key, Docker, or cloud account is needed. The server does not automatically start when the computer boots.

The first setup was verified with Homebrew Python 3.11.15 and `uv` on macOS. If Python 3.11 is installed outside your PATH, pass its full path to `--python`. Dependencies are pinned in `uv.lock`.

Tasks and groceries are stored in `data/steward.sqlite3`, which is excluded from Git. Pulling the repository on Windows transfers code and project instructions, **not your list data**. Stop the server before copying the database as a simple local backup; keep private backups outside Git. The file is not application-encrypted; protect it through your device's account and disk security.

The grocery update automatically upgrades schema version 1 to 2 without changing task records. A local pre-upgrade backup was saved at `backups/before-groceries.sqlite3` on the development Mac; it is excluded from Git. Future database upgrades should also be preceded by a backup.

This first slice is for this computer only and has no login. Keep the loopback binding above; do not expose it through a LAN, tunnel, or reverse proxy before authentication is implemented. It is not yet the phone-accessible PWA described in the brief. See [the scope decision](docs/decisions.md#002--start-with-a-mac-local-task-list) for the incremental approach.

Run automated checks from the repository root:

```sh
.venv/bin/python -m pytest -q
```

For Windows development, the corresponding virtual-environment executable is `.venv\\Scripts\\python.exe`; Windows operation has not yet been verified.

## Working across machines

Start with [shared instructions](AGENTS.md) and the [current handoff](docs/status.md). Record accepted decisions in the [decision log](docs/decisions.md). These files travel with the code through Git; local chat history and machine configuration do not.

Before switching machines, review, commit, and push the work to your personal remote. On the other machine, start with a clean working tree and fetch/pull the changes before continuing. Keep credentials and runtime data outside Git.

## First delivery

Build a private application for tasks and grocery lists. A successful first delivery lets the owner sign in from an iPhone, create and complete items, and find those items after restarting the server. AI is added after this foundation works.

Use personal accounts, credentials, repositories, and data exclusively. Never commit secrets, database files, private exports, or production logs.
