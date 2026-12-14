# Output and handoff

## Auto-mode trace block (required first in Auto)

```
Run mode: auto
Detected family: <family> (giống <source game>) — confidence: high|medium|low — reasons: <2–3 mechanics matched>
Preset applied: <preset file> | none → placements proposed by the skill's rules and applied
Assumptions: platform=<...> (from brief|default TikTok), revenue model=<...> (TikTok: Ads-only | Android: preset|default Hybrid), <other>
Flags: <"cần review" if confidence low (information only); rows dropped/adapted from preset and why>
```

## Exported plan file (automatic after Step 6)

- **Location:** `monet-plans/` in the current working directory (create it if missing). No filesystem (e.g. chat-only ChatGPT): attach it as a downloadable `.md` file, or else one Markdown code block the user can save.
- **Name:** `<game-slug>_<platform>_<YYYY-MM-DD>.md`, e.g. `drink-rush_tiktok_2026-12-06.md`. Re-export on the same day → add `_v2`, `_v3`; never overwrite an earlier export.
- **Language:** Vietnamese (user's language); IDs and code names unchanged.
- **Sections, in order:**
  1. Header: game, build/version, platform, revenue model, market, run mode, date, verification limits (e.g. "chưa xem gameplay chạy thật").
  2. Auto trace block (Auto mode only).
  3. Detected family + preset applied (or none), with the reasons.
  4. Game summary: core loop, economy, progression, win/lose, navigation points.
  5. Audit table: ID, placement/trigger, current state, status, proposal.
  6. Decision log: each open ID, options offered, choice made, who decided (user / preset default / Auto default).
  7. Final monetization table (format below).
  8. New features and changed flows; free path, cancel/error/no-fill rules; Interstitial rules.
  9. Implementation priority (1–3 items) and open questions.
- The file is the full record; the chat shows the plan (sections 7–9) plus the file path.

### Section 10 — Nhật ký triển khai (appended by Step 7)

Append to the same file; one sub-block per implementation run, dated:

```
## 10. Nhật ký triển khai — <YYYY-MM-DD> (<toàn bộ | mục ưu tiên>)
Files edited: <paths> (original kept: <path> | repo branch/commit if any)
| ID | Đã làm | Kiểm tra code | Chạy thử demo (xem hết / hủy / no fill) | Kết quả |
| --- | --- | --- | --- | --- |
Skipped: <ID — reason, e.g. too complex in minified bundle, do in source>
Note: simulator/demo results do not prove real ads work.
```

## Default: short product plan

State platform, chosen revenue model and known market/goal. IAP-only: remove all ads from the table; never add RV offers to hit a number. Missing gameplay or conflicting builds: put the draft label and verification limits at the top.

| Platform | ID / format | Screen / button / trigger | Reward | Conditions / limits | Existing / fix / new |
| --- | --- | --- | --- | --- | --- |

- List only chosen proposals, or mark "đề xuất chưa chốt". Format column: `RV` or `Interstitial` (same on TikTok and Android; TikTok uses a real interstitial). Reward for Interstitial: "Không có".
- Both platforms: two tables or two rows with the same logical ID. IAP rows only in the Android part (TikTok has no IAP).
- Add new-feature/flow descriptions when needed: function, location/condition, free → RV, reward, expiry/reset. Do not repeat the whole table.
- Short rules: free path, one-time grant, cancel/error/no-fill, duration, cap/reset. Preset numbers are labelled with the preset; other new numbers are initial test config.
- Target count: the preset's placement set when a preset is loaded; otherwise 6–8 useful RV opportunities for full Ads-only/Hybrid designs. Name 1–3 priority items for an MVP. If the user changes one point, return only that point.

## IAP or Hybrid

Describe pack value, trigger, contents, consumable vs permanent, trial/ownership, limits and economy impact. Unknown prices/currency are "cần chốt" or a labelled proposal; never invent benchmarks. Define what "Remove Ads" removes; it does not remove voluntary RV by default. Keep RV and IAP values consistent for the same need. Note platform/build purchase capability to verify.

## Technical handoff — only on request

Expand per [technical](technical.md): trigger/state, one-time reward, save/reset, callback/no-fill/timeout, lifecycle, acceptance. For IAP add pending/cancel/error, transaction validation, one-time fulfilment and entitlement restore. Name APIs from the real SDK after checking current docs; never present pseudo-APIs as existing.

Data analysis requests: list events/denominators, baseline/control, variants, primary KPI and guardrails. Never present benchmarks, sample sizes or win thresholds as given facts. Formulas: ads revenue/day = impressions/day × eCPM/1000 per placement/geo; ARPDAU = daily revenue/DAU (same scope); ROAS D7 = attributed D7 revenue/UA spend (same cohort).

Add backlog/owner/dependencies only when needed. The exported plan is one clean consolidated file per export; never bundle old playbooks or sample game source. A technical handoff, when requested, goes into the same file as an extra section. ZIP the skill only on explicit request.
