---
name: feature-implementation
description: Implement a bounded game feature using existing architecture and approved patterns.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill feature-implementation`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Locate the responsible module and reusable behavior. Define accepted input/output and failure paths. Implement only task scope. Run formatter, analysis and compile before targeted behavioral/runtime verification. Do not create a generic framework without demonstrated need.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
