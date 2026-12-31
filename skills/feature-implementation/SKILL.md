---
name: feature-implementation
description: Implement a bounded game feature using existing architecture and approved patterns.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill feature-implementation --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Locate the responsible module and reusable behavior. Define accepted input/output and failure paths. Implement only task scope. Run formatter, analysis and compile before targeted behavioral/runtime verification. Do not create a generic framework without demonstrated need.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
