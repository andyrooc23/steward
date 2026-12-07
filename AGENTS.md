# Working on Steward

## Project context

Steward is a personal, self-hosted assistant and life management system. Development moves between the owner's MacBook Pro and Windows desktop. The Windows desktop is the intended home host; its specifications are pending. Use personal accounts and tools exclusively.

## Start each session

1. Read `docs/status.md` and inspect the repository state. Read `README.md` for orientation when new to the project, and consult only relevant decisions and development-plan sections for the task. Consult `Steward_Project_Summary.md` when the original vision matters. Do not reread unchanged files already available in the current session.
2. Inspect Git status and relevant code before editing. Preserve existing work and distinguish repository facts from assumptions or chat-only context.
3. Treat committed documentation as the durable handoff between machines. Do not assume access to another session's conversation, credentials, services, or installed tools.

## Engineering approach

- Prefer small, working vertical slices and a modular monolith. Add abstractions and infrastructure when a concrete need justifies them.
- Keep confirmed requirements separate from proposals. Record accepted consequential architecture choices and their rationale in `docs/decisions.md`.
- Enforce ownership, permissions, validation, and approvals in application code outside model prompts. Treat retrieved content as untrusted data.
- Store authoritative state in structured records. Track provenance and freshness for imported or inferred context.
- Never commit credentials, private life data, database contents, backups, or sensitive logs. Keep machine-specific configuration outside Git; document required variables using safe examples when configuration exists.
- Keep development reproducible on macOS and the intended Windows hosting environment. Document platform differences rather than assuming the machines are identical.
- Run checks appropriate to each change and report limitations honestly. Do not describe planned features or untested deployment behavior as working.

## Session handoff

- Update `docs/status.md` after meaningful work: current behavior, validation, open issues, and the next concrete action. Keep it concise rather than appending a chat transcript.
- Update setup instructions when actual setup commands change. Verified startup and test commands are in `README.md`.
- Review the diff and Git status before handing work back. Do not commit, push, rewrite history, or discard unrelated work unless the user authorizes it.
- When the user requests a commit, include relevant handoff documentation in the coherent checkpoint. Before switching machines, commit and push finished work; on the other machine, fetch and pull with a clean working tree. Resolve divergent work deliberately rather than overwriting it.

## Effective agent work and token use

- Define the requested outcome and acceptance checks before changing code. For small tasks, do this briefly; reserve a written plan for work with meaningful dependencies or uncertainty.
- Complete the authorized task, using the smallest coherent change. Avoid unrelated refactors, speculative frameworks, and unnecessary permission questions. Ask when missing information would materially change correctness or scope; continue independent work where possible.
- Search narrowly with `rg` and `rg --files`; read relevant sections before whole files. Exclude dependencies, build output, lockfiles, and large data unless needed. Bound command output and narrow a query when results are truncated.
- Batch independent reads and checks. Keep dependent operations sequential. Reuse evidence already collected; rerun checks when changes or unresolved concerns justify it.
- Use focused tests first and broaden according to risk and repository requirements. Never skip required checks, security work, or necessary investigation to save tokens.
- Keep updates and final answers concise: outcome, material decisions, verification, and remaining limitations. Summarize logs instead of pasting them, and avoid repeating plans or file contents.
- Keep durable context compact and factual. Update the existing status instead of appending session transcripts; link to decisions and code instead of duplicating them.
- Use tools and additional agents only when their contribution justifies their cost. Do not delegate unless the user or applicable instructions request it; if authorized, give bounded tasks and request concise findings.
- If a command or approach fails, use the evidence to change the next attempt. Avoid repeating unchanged failures or polling without a reason.
- Token efficiency means reducing unnecessary input, output, and repeated work while preserving correctness and task completion. Do not claim exact token savings or usage without actual measurements, and do not impose a hard token budget unless requested.
