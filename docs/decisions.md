# Decision log

Record consequential accepted decisions here with context, rationale, and consequences. Proposed choices stay in the development plan until explicitly accepted or validated during implementation.

## 001 — Share development context through Git

Status: Accepted. Date: 2026-12-06.

Development alternates between a traveling MacBook Pro and a Windows desktop. Local assistant conversations cannot be the only project record.

Keep shared working instructions in `AGENTS.md`, current state and next actions in `docs/status.md`, requirements and milestones in `docs/development-plan.md`, and accepted architecture decisions here. Update these alongside relevant code changes and transfer them through ordinary commits and the personal Git remote.

Consequences: each machine can resume from repository context. Uncommitted work and chat-only conclusions do not transfer automatically. Secrets, runtime state, and private personal data require separate handling and must not be synchronized through the source repository.

## 002 — Start with a Mac-local task list

Status: Implemented first-slice choice; revisit for remote deployment. Date: 2026-12-06.

The owner asked for the easiest useful feature to begin using on the Mac now. Docker is not installed, while Python 3.11 and `uv` are available.

Use the proposed FastAPI backend with SQLite and a plain HTML/CSS/JavaScript interface for adding, completing, and reopening tasks. Keep the application bound to `127.0.0.1`. A versioned initial schema and task service keep persistence separate from HTTP handling. Pin dependencies through `uv.lock`.

This is a narrower local prototype preceding milestone 1A, not completion of the authenticated backend or phone deployment. There are no accounts, external connections, AI calls, task editing, or deletion yet. Host/origin checks and a custom write header provide browser request protections, not authentication or protection against other local processes.

Increment (2026-12-06): added one local grocery checklist with optional free-text quantities and bought/unbought status. It shares the database through schema migration 2 and remains separate from tasks. The initial API uses `/api/v1/groceries`; the multi-list contracts in the development plan remain future proposals. Quantities are displayed as entered, without conversions or automatic merging.

Consequences: Steward is useful without configuring containers, accounts, or models. PostgreSQL and Ionic/Angular remain proposals for later stages; moving to them requires explicit migrations and frontend work. Data remains local to each machine and outside Git. Add authentication and ownership before any network-accessible deployment, and add bounded queries before expanding the task interface to larger datasets.
