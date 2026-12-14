---
name: runtime-validation
description: Execute game scenarios, diagnose runtime performance, and collect evidence in an actual engine or build, including TikTok Mini Games.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill runtime-validation`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Identify build/revision, engine version, device and scenario. Use configured tools; capture console errors and relevant performance measurements. Reproduce failures with steps. Missing engine/device is BLOCKED. Never substitute static review for a runtime result.

For TikTok Mini Game performance, use [workflow.md](workflow.md) and the resources listed by preflight. Audit earlier changes against the actual running bundle and same-phase measurements. Make fixes only within the authorized task scope, then validate runtime measurements and build evidence separately. Use the Send Me Flying case study when reviewing an earlier optimization that left lag or visual regressions.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
