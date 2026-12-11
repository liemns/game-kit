# Shared operating contract
1. Before EACH skill invocation, resolve the plugin root from this SKILL.md and run `python "<plugin-root>/tools/gamekit.py" preflight --project "<game-root>" --skill <skill-name>`. Supply `--task <id>` when a task exists. Do not assume the current directory is the plugin root. If Python/tools are unavailable, report BLOCKED for those checks.
2. Read only preflight's listed context. Read related code by symbol/diff; do not scan or print the whole repository. Summarize findings, not process narration.
3. Use existing project conventions. An unapproved profile is a proposal, not an accepted design. Missing consequential decisions block dependent work only.
4. Before edits, agree a bounded task: goal, allowed files, acceptance criteria, evidence. Use init-task for durable handoff; simple read-only work can remain ephemeral.
5. Respect task scope and architecture. No unsolicited dependency/framework changes, broad refactors, disabled checks, reduced thresholds, production writes or publications.
6. Run deterministic checks first, then one targeted reasoning review. Extra reviewers only when task risk and authorization justify them. Do not automatically spawn agents.
7. Record PASS, FAIL, NOT_RUN, BLOCKED, NOT_APPLICABLE or WAIVED per acceptance criterion. PASS needs evidence; exceptions need a reason and owner decision reference. Never infer runtime success from source inspection or a mockup.
8. Evidence belongs to the current task revision. Revalidate after relevant changes. Handoff includes files changed, findings with file/line/evidence, remaining work and artifact hashes.
9. Check main's version metadata at most once per 24h. When a newer stable version exists and this project's tasks are closed, automatically use the detected native plugin manager. Never overwrite package files directly. On RELOAD_REQUIRED stop dependent mutations and reload the host before invoking the skill again. Keep failures cached; offline mode and GAMEKIT_AUTO_UPDATE=0 prevent installation. Current-project task locks defer GameKit-managed updates; external host auto-updates and other projects remain outside this guard.
10. Hard enforcement belongs in validators, tool permissions and required CI checks. These instructions cannot force a host to invoke a skill or grant permissions. Never claim native integration or runtime validation that was not exercised.

Completion requires all mandatory criteria PASS or explicitly approved exceptions, matching revision and evidence hashes. Schema validity alone never proves functional or visual quality.
