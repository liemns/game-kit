---
name: game-qa
description: Review game behavior, reproduce bugs and run scoped regression scenarios.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill game-qa`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Derive cases from changed behavior and task acceptance. Include expected/actual result, environment, revision, steps and evidence for each bug. Retest affected paths after fixes. Keep visual, functional, performance and monetization results distinct.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
