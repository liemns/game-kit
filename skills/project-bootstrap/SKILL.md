---
name: project-bootstrap
description: Initialize GameKit project profiles after inspecting an existing game or an explicitly requested new project.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill project-bootstrap`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Inspect engine/version, platforms, conventions and tool availability. Run init-project only when initialization is requested. Fill discovered facts and mark unapproved decisions. Preserve existing agent instruction files. Output a short capability matrix and unresolved decisions.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
