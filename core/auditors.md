# External auditor contract
Optional providers: SonarQube CLI/MCP; Claude PR Review Toolkit; targeted native reasoning review.
No provider is bundled, installed, authenticated or invoked by default.
Inspect provider capabilities, pinned version, license, credentials, data handling and cost before enabling. Never embed secrets in configuration or evidence.
Use ONE reasoning reviewer per task unless deeper review is justified and authorized. No default multi-agent orchestration or parallel suites.
Normalize findings as {rule_id, severity, file, line, evidence, revision, verification_status}. A model confidence score is not proof. Findings are advisory until verified; deterministic required checks and owner review govern merge.
Plugins for Claude are not automatically portable to Gemini/Codex. Adapter availability must be tested and recorded.
