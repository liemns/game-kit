---
name: project-bootstrap
description: Initialize GameKit project profiles after inspecting an existing game or an explicitly requested new project.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill project-bootstrap --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Inspect engine/version, platforms, conventions and tool availability. Run init-project only when initialization is requested. Fill discovered facts and mark unapproved decisions. Preserve existing agent instruction files. Output a short capability matrix and unresolved decisions.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
