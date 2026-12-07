# Steward — Personal Life OS

## Project vision
Build a self-hosted, proactive AI personal assistant and digital housekeeper that maintains persistent context across everyday life. Steward should reduce the mental overhead of managing work, training, meals, groceries, household responsibilities, schedules and personal goals. It should proactively offer useful recommendations, ask follow-up questions, execute approved tasks and learn from feedback—not simply respond to chat messages.

## Deployment and user experience
- Host the backend, database, scheduled workflows and optional local AI inference on my existing Windows desktop at home.
- Use an iPhone app as the primary client, accessible both at home and remotely; also support a desktop browser or dedicated home display.
- Start with an installable Ionic/Angular progressive web app (PWA); later package with Capacitor for native iOS functionality using my MacBook and Xcode.
- Use Tailscale for private remote connectivity, HTTPS and application-level authentication. Avoid exposing the server directly to the public internet.
- The desktop must remain awake and connected for continuous operation; configure automatic startup, service recovery and backups.

## Core capabilities
| Domain | Capabilities |
|---|---|
| Executive assistant | Read Gmail and Google Calendar, summarize important messages, prepare meetings, track follow-ups, recommend focus blocks and draft responses. |
| Fitness | Import Strava activities, log strength workouts, ask about perceived exertion and recovery, maintain training history and recommend plan adjustments. |
| Nutrition | Plan meals, suggest recipes, track dietary preferences and optionally track nutrition goals. |
| Kitchen and groceries | Maintain pantry inventory and leftovers, calculate missing recipe ingredients, create shared shopping checklists and track recurring purchases. |
| Productivity | Establish daily priorities, track tasks and habits, recommend realistic schedules and review progress. |
| Household | Manage chores, maintenance, reminders and shared responsibilities. |
| Research | Monitor airfare, products, sports and other user-defined interests; notify on meaningful developments. |
| Personal context | Maintain goals, preferences, commitments, projects, historical feedback and separate personal/shared household information. |

## Primary recurring workflows
1. **Morning briefing:** Combine calendar, priority email, tasks, workouts, meal plan and relevant updates into a concise daily overview with recommendations.
2. **Throughout the day:** Monitor relevant changes, suggest actions and notify only when useful. Allow natural-language requests, list updates and manual workflow execution from the phone.
3. **Workout review:** On new activity or manual entry, ask for subjective feedback, record it and use it to inform future training recommendations.
4. **Evening review:** Ask about completed priorities, workouts and meals; capture feedback and prepare for tomorrow.
5. **Weekly planning:** Review progress, plan workouts and meals around the calendar, generate groceries and establish priorities for the coming week.

## Proposed architecture
```text
 iPhone PWA / Native App / Desktop Browser
                    |
        Private Tailscale network + HTTPS
                    |
           Windows Home Desktop
                    |
        FastAPI + Authentication Layer
                    |
       Central AI Orchestrator / Tool Registry
         |          |           |          |
       Memory    Scheduler   Workflows   Model Router
         |          |           |          |
       PostgreSQL   Job Store   Domain Modules
                                |
            Gmail / Calendar / Strava / Other APIs
```
Start as a modular monolith, not a fleet of microservices or autonomous agents. Domain modules expose typed tools and structured data to a central orchestrator. Use deterministic logic for routine operations and LLM reasoning where it adds value. Introduce multi-step agent workflows only as needed.

## Proposed technology stack
| Layer | Initial choice |
|---|---|
| Host | Existing Windows desktop; WSL2/Docker Compose where appropriate |
| Backend | Python, FastAPI, Pydantic |
| Frontend | Ionic + Angular PWA; Capacitor later |
| Database | PostgreSQL; pgvector only when semantic retrieval is needed |
| Scheduling | APScheduler with persistent job state, or equivalent |
| AI | Ollama for local models; optional separately authorized cloud LLM API |
| Orchestration | Custom typed tool registry and workflows; LangGraph optional |
| Integrations | Gmail, Google Calendar, Strava APIs; OAuth 2.0 |
| Remote access | Tailscale + HTTPS + app authentication |
| Notifications | In-app feed and Web Push initially; native push later |
| Development | Personal ChatGPT (including desktop app), local development tools and Git; no Cursor or corporate development tools |

The final local model and hosting configuration depend on desktop CPU, GPU, VRAM and RAM. ChatGPT is the development assistant for this personal project. Do not assume a ChatGPT subscription provides inference API access for Steward; any cloud API usage requires separate access and billing.

## Memory and state design
- Store workouts, tasks, pantry items, recipes, meal plans, events, goals and workflow executions as structured relational data.
- Store conversational summaries, preferences and reflections with semantic retrieval only where useful.
- Track provenance, timestamps, freshness and whether a fact is confirmed or inferred. Do not pretend that pantry inventory or external data is current when it has not been updated.
- Separate personal data from shared household data; provide inspect, edit, export and deletion controls.
- Feedback loop: plan → execute → reflect → learn. Recommendations should account for cross-domain constraints (e.g. calendar availability, training load, ingredients and personal preferences).

## iPhone application concept
- **Today:** Morning briefing, upcoming events, priorities, meals, workout and recommendations.
- **Ask:** Conversational interface for questions, requests and approved tool execution.
- **Lists:** Interactive grocery, household and personal task checklists.
- **Health:** Training history, workout check-ins, meal plans and nutrition goals.
- **Tasks:** Scheduled workflows, manual execution, status, history and approvals.

## MVP and development sequence
1. **Infrastructure:** Backend, database, authentication, private connectivity and PWA running on iPhone. Persistent CRUD for lists and tasks.
2. **Read-only integrations:** Connect personal Gmail and Calendar; retrieve and summarize information with source references.
3. **AI tool calling:** Add model abstraction, tool registry, conversational interface and permission checks.
4. **Daily workflows:** Scheduled morning briefing and evening review; persist recommendations and feedback; deliver notifications.
5. **Fitness and household:** Strava import, workout check-ins, recipes, meal plans, inventory and grocery generation.
6. **Weekly planning and deeper intelligence:** Cross-domain planning, memory retrieval, recommendation feedback, optional voice, native iOS packaging and shared household accounts.

### MVP acceptance criteria
- Access Steward from iPhone on home Wi-Fi and cellular through the private network.
- Create, complete and retrieve persistent tasks and grocery list items.
- Ask questions about authorized Gmail and Calendar data and receive grounded answers.
- Receive a scheduled morning briefing without opening the app, with a persistent in-app copy and execution history.
- Record an evening check-in and retrieve it in a later session.
- Restart the server without losing data or scheduled job definitions; failed jobs are visible and recoverable.

## Security and engineering principles
- Start with read-only OAuth scopes; require explicit approval for sending email, changing calendars, purchases or other consequential external actions.
- Treat email, web pages and retrieved documents as untrusted data, not executable instructions. Validate tool arguments and enforce permissions outside the LLM.
- Secure credentials, encrypt backups, redact sensitive logs, and limit what is sent to cloud models. Local hosting alone does not guarantee privacy.
- Keep this project entirely separate from corporate accounts, tools, repositories, credentials and information. Use personal accounts and personal data only.
- Use idempotent jobs, retries, deduplication, audit logs and visible workflow status. Avoid excessive notifications and unnecessary LLM calls.
- Keep user control central: Steward recommends and assists rather than optimizing every minute of life.

## Open decisions
- Windows desktop specifications and expected uptime/power usage.
- Local versus cloud inference models and budget.
- PWA notification setup and OAuth configuration for personal integrations.
- Exact fitness, recipe and grocery data sources; availability and permissions must be verified.
- Household sharing, offline behavior, backup destination and retention policy.

## Instructions for the next AI development session
Use this summary as the project brief. This is a personal project developed with personal ChatGPT access, not Cursor or corporate Copilot. Provide implementation guidance, code, tests and local setup commands suitable for this workflow. Help turn it into an incremental, testable implementation. Begin with the infrastructure MVP, propose a repository structure, API/data contracts and setup steps, and keep architecture simple until real usage justifies additional complexity. Clearly separate confirmed requirements from proposed technology choices. Do not assume access to my accounts, hardware or credentials; ask for those details only when needed. Prioritize working vertical slices over building every module at once.
