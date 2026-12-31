---
name: coding-standards
description: Apply a game's configured coding conventions to scoped code changes.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill coding-standards --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Use native formatter/linter configuration as authority for machine-checkable style. Read a relevant approved pattern when needed. Preserve public contracts. Do not introduce new patterns or sweep unrelated files to satisfy personal preferences.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
