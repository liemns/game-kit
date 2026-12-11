---
name: code-validation
description: Run configured deterministic code checks and report actual results without invented success.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill code-validation`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Inspect checks.json before executing commands. Use run-checks for selected authorized check IDs. No shell command strings, silent check suppression or threshold changes. Log failures and distinguish compile, analysis, tests and runtime. Passing configured checks is not complete game QA.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
