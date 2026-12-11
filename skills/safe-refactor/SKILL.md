---
name: safe-refactor
description: Refactor a bounded area of game code while preserving agreed observable behavior.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill safe-refactor`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Record baseline behavior and affected callers. Keep functional changes separate unless authorized. Use compiler and meaningful regression checks; inspect serialized fields/assets and public API when relevant. Stop dependent work when preservation cannot be verified.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
