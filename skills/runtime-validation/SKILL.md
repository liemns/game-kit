---
name: runtime-validation
description: Execute defined game scenarios and collect runtime evidence in an actual engine or build.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill runtime-validation`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Identify build/revision, engine version, device and scenario. Use configured tools; capture console errors and relevant performance measurements. Reproduce failures with steps. Missing engine/device is BLOCKED. Never substitute static review for a runtime result.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
