---
name: coding-standards
description: Apply a game's configured coding conventions to scoped code changes.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill coding-standards`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Use native formatter/linter configuration as authority for machine-checkable style. Read a relevant approved pattern when needed. Preserve public contracts. Do not introduce new patterns or sweep unrelated files to satisfy personal preferences.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
