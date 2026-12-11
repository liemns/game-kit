---
name: ui-reskin
description: Reskin game UI to an approved art direction while preserving specified behavior.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill ui-reskin`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Map screen states and existing tokens before edits. Keep purchase logic, analytics contracts and navigation unless in scope. Apply the selected profile. Check target sizes, text overflow, input, disabled/loading/error states and engine interaction. Separate mockup evidence from running-game evidence.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
