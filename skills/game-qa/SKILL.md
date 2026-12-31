---
name: game-qa
description: Review game behavior, reproduce bugs and run scoped regression scenarios.
---

Read ../../core/contract.md once per session. Each invocation run python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill game-qa --brief. Root is two levels up. Add --task <id> for tasks. Load only listed context. BLOCKED or RELOAD_REQUIRED stops dependent work.

Derive cases from changed behavior and task acceptance. Include expected/actual result, environment, revision, steps and evidence for each bug. Retest affected paths after fixes. Keep visual, functional, performance and monetization results distinct.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
