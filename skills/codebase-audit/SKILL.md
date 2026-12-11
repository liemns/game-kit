---
name: codebase-audit
description: Audit existing game code conventions, dependencies and architectural drift without broad edits.
---

Read ../../core/contract.md once per session. Before every invocation run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill codebase-audit`; add `--task <id>` for task work. Plugin-root is two levels above this skill directory. Load only listed context. If preflight is BLOCKED or RELOAD_REQUIRED, do not continue dependent mutations.

Sample representative modules and inspect related call sites. Distinguish baseline issues from new violations. Report file/line, governing rule and concrete consequence. Do not infer whole-repository safety from a sample. Propose bounded remediation tasks.

Use ../../core/workflow.md for task creation and handoff only when needed. Return a short result, findings, checks and remaining blockers.
