# Steward development plan

## Requirements and proposals

Confirmed requirements from the brief:

- Personal use, local hosting on the existing Windows desktop, and private remote access from an iPhone.
- Persistent context across tasks, household, nutrition, fitness, schedules, and goals.
- Useful proactive assistance with controllable notifications and visible history.
- Personal and household information kept separate, with inspect, correct, export, and delete controls.
- Explicit approval before consequential external actions; read-only integrations first.
- Simplicity, privacy, extensibility, maintainability, and separation from corporate systems.

Proposed choices from the brief, pending implementation validation:

- Python/FastAPI/Pydantic backend, PostgreSQL database, and Ionic/Angular PWA.
- Windows hosting through WSL2 and Docker Compose where practical.
- Tailscale, HTTPS, and separate application authentication.
- A persistent scheduler, local model inference through Ollama, and an optional authorized cloud provider.

Do not select model sizes, dependencies, or platform-specific deployment commands until their current requirements and compatibility are checked. No cloud inference access or budget is assumed.

## Architecture

Start with one backend application, one database, and one frontend. Keep domain boundaries in Python packages rather than separate services. Background processing may run as a separate process from the same backend codebase when scheduled workflows arrive.

```text
iPhone / browser
    | private connection + HTTPS + application session
    v
HTTP API -> application services -> PostgreSQL
                    ^
                    |
          workflows and typed tools
             |               |
       integration adapters  model adapter
```

HTTP endpoints, scheduled workflows, and AI tools must call the same application services. Those services enforce ownership, validation, and permissions. Models propose typed actions; they never receive unrestricted database or shell access.

Use explicit SQL migrations from the first database schema. Prefer ordinary relational queries for structured facts. Add full-text or semantic retrieval only after real questions demonstrate a need. A chat transcript is not the authoritative record for tasks, commitments, or inventory.

Proposed repository layout:

```text
backend/
  app/
    api/                   HTTP contracts and session handling
    core/                  configuration and security
    db/                    connections and shared persistence utilities
    domains/
      tasks/               task models and application services
      lists/               lists and list-item services
    integrations/          external API adapters, added as needed
    workflows/             durable execution and scheduling, added later
    ai/                    model adapters and tool schemas, added later
  migrations/
  tests/
frontend/                  Ionic/Angular application
deploy/                    local deployment and backup instructions
docs/
```

Create packages when needed; this layout is not a requirement to build empty abstractions.

## First-slice data and API contracts

Use UUID identifiers, timezone-aware UTC timestamps, and an owner derived from the authenticated session. Store the owner's IANA timezone separately for local dates and future scheduling. A client must never choose its authorization identity in a request body.

| Record | Initial fields |
| --- | --- |
| User | id, display_name, timezone, created_at |
| Task | id, owner_id, title, notes, due_date (optional local date), completed_at (optional), version, created_at, updated_at |
| List | id, owner_id, name, kind (grocery or general), version, created_at, updated_at |
| ListItem | id, list_id, title, quantity (optional free text), completed_at (optional), version, created_at, updated_at |

Begin with one owner account and private records. Add household membership and resource authorization before supporting a second account; hiding content in the UI is insufficient isolation. Grocery quantities are free text initially; defer unit conversion and pantry inference.

Proposed API prefix: `/api/v1`. Request and response schemas should be generated from the backend contracts for frontend use.

| Endpoint | Contract |
| --- | --- |
| `GET /health/live` | Process liveness; no private details |
| `GET /health/ready` | Readiness including database connectivity; no private details |
| `POST /session` | Authenticate using the chosen owner-auth mechanism |
| `DELETE /session` | Revoke the current session |
| `GET /me` | Current owner profile |
| `GET /tasks` | Cursor-paginated owner tasks; optional completion filter |
| `POST /tasks` | Create a task; require a nonblank bounded title |
| `PATCH /tasks/{id}` | Update fields or completion state; require expected version |
| `DELETE /tasks/{id}` | Delete an owned task |
| `GET /lists`, `POST /lists` | Retrieve or create owned lists |
| `GET /lists/{id}/items`, `POST /lists/{id}/items` | Retrieve or create list items |
| `PATCH /lists/{id}/items/{item_id}` | Update an item or completion state; require expected version |
| `DELETE /lists/{id}/items/{item_id}` | Delete an owned list item |

Creation returns `201`; successful deletion returns `204`. Version conflicts return `409` and prompt the client to refresh. Return `404` for absent or inaccessible records. Validate that an item belongs to its URL list. Bound text and page sizes. Use a consistent error body with a code, safe message, and request ID. Never include secrets or private record bodies in logs.

Use secure, HttpOnly session cookies and same-origin hosting as the initial authentication design proposal. Define credential provisioning, revocation, login throttling, cookie policy, and CSRF defenses before exposing private data. Private networking complements authentication; it does not replace it.

## Delivery milestones

Progress update (2026-12-06): narrower Mac-local task and grocery-list slices are implemented ahead of milestone 1A, using FastAPI, SQLite, and a plain browser interface. They validate basic persistent use without Docker or external accounts. They do not meet milestone 1A's authentication and general list-management requirements or milestone 1B's phone/deployment requirements. See decision 002 and the README for current scope and startup instructions.

Each milestone ends with a usable demonstration and a short review of what was actually useful. No calendar estimates until hardware and available development time are known.

| Milestone | Deliverable | Acceptance check |
| --- | --- | --- |
| 0. Host and development baseline | Verify hardware, hosting approach, personal tooling, repository setup, and selected dependency versions | Document reproducible local startup and home-host constraints; no credentials in source |
| 1A. Persistent backend | Database migrations, owner authentication, task/list services, API | Create, complete, reload, and delete records; restart preserves data; unauthenticated requests fail; ownership and stale-write checks pass |
| 1B. Phone-accessible foundation | Small PWA with Today and Lists; private HTTPS deployment | Sign in and manage tasks and groceries on home Wi-Fi and cellular; startup/recovery works; backup restores into a clean database |
| 2. Calendar evidence | Read-only Calendar connection and local event cache | Retrieve a bounded date range; display source and refresh time; handle revoked access; reconnect without duplicates |
| 3. Grounded assistant | Model adapter, typed read tools, Ask screen; then read-only Gmail | Answer calendar/email questions with source references; show missing or stale evidence; reject unauthorized tools and injected instructions |
| 4. Proactive daily loop | Morning briefing, evening check-in, notification preferences, execution history | Briefing persists and is delivered while the app is closed; check-in survives later sessions; restart, retry, and missed-run behavior demonstrated |
| 5. One household/fitness loop at a time | Choose Strava check-ins or meal-to-grocery workflow based on actual use | Complete the chosen workflow, inspect its sources, correct it, and use the correction later |
| 6. Cross-domain planning | Weekly planning, useful memory retrieval, household sharing if needed | Plans respect calendar constraints, ownership, user preferences, and feedback; recommendations remain editable |

Calendar precedes Gmail to reduce the first integration's scope. Morning delivery is not considered complete merely because a briefing was generated: phone delivery must be tested under the actual PWA, network, and notification conditions.

## Durable jobs and memory

When scheduling is introduced, store schedules and run records durably. Each scheduled occurrence needs a stable identity, status, timestamps, attempts, and a safe failure summary. Define overlap, retry, missed-run, timezone, and daylight-saving policies explicitly. Keep one scheduler authority; running an API with multiple workers must not start multiple schedulers accidentally.

Assume a job can run again after a crash. Use uniqueness constraints and idempotent writes; external side effects need their own deduplication strategy. Persist notification intents with workflow results and track delivery attempts separately. Do not promise exactly-once delivery.

Introduce memory in three forms as needed:

- Authoritative structured records for explicit user entries and imported facts.
- Editable preferences and context with source, observed time, confirmation state, scope, and supersession history.
- Derived summaries and recommendations linked to their evidence and generation time.

An inference must not silently become a confirmed fact. Deleting source data must also address summaries, retrieval indexes, and retention in backups. Define retention and export behavior before broad ingestion.

## Privacy and operation

External content is untrusted input. Tool permissions, ownership, and approval checks run outside model prompts. When external writes arrive, approvals should bind to the exact action and arguments, expire, and be revalidated at execution.

Keep local inference and cloud inference behind the same small adapter. Cloud use requires an explicit provider choice, credentials, budget, and data-sharing policy. Keep the first useful task/list slice independent of model availability.

Back up database data and necessary configuration, encrypt off-host copies, and test restoration. Keep secrets separate from source and logs. Document recovery after Windows reboot, network loss, database failure, and inference unavailability. Proactivity should honor quiet hours, avoid repeats, and prefer a digest when updates are not urgent.

Defer microservices, autonomous agent teams, vector databases, elaborate event infrastructure, voice, native packaging, and broad account ingestion until a demonstrated need justifies them.

## Immediate next decisions

1. Home desktop: Windows version, CPU, RAM, GPU/VRAM, free disk, and expected uptime. This determines deployment validation and later local inference options.
2. First daily pain point: tasks/groceries by default; adjust if another workflow would provide substantially more value.
3. Before remote deployment: authentication mechanism, private network/HTTPS setup, backup destination, and recovery procedure.

Development can begin on this Mac with API and database work before the home deployment is ready. Phone access, notification reliability, and Windows recovery remain explicit deployment checks rather than assumptions.
