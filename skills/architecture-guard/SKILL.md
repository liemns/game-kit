---
name: architecture-guard
description: Review module boundaries, dependency direction and public API changes in game code.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill architecture-guard --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Read architecture rules and relevant decision records. Trace changed dependencies and callers. Report actual violations with evidence. Use existing checks when available; this scaffold does not infer or enforce engine-specific boundaries automatically.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
