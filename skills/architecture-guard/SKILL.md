---
name: architecture-guard
description: Review module boundaries, dependency direction and public API changes in game code.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill architecture-guard`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Read architecture rules and relevant decision records. Trace changed dependencies and callers. Report actual violations with evidence. Use existing checks when available; this scaffold does not infer or enforce engine-specific boundaries automatically.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
