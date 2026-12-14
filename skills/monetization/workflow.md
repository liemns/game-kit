# Gameflix Monetization

**v4.0.0 · 10/12/2026 — TikTok Interstitial uses a real interstitial (`TTMinis.game.createInterstitialAd`), the rewarded no-reward path is removed; TikTok ad gap 60 s for RV → Inter and Inter → Inter, none before an RV (Android keeps 120 s); "Ad timeout" replaces "watchdog" (interstitial 60 s on both platforms, game stays paused/muted after a timeout until the ad is gone; rewarded 145 s); Combat Racing `wipeout` Interstitial removed (mid-race); event tracking moved out of the skill to the team's tracking doc; v3.7.0: TikTok is always Ads-only (no IAP); tutorial keeps the original game (boosters/helpers rules start after it); v3.6.0: presets updated (Combat Racing pickups → Ads boosters, Runner road boosters uncapped, tycoon crew Ads-only); Auto applies its own placements without a GD-approval label; walk-around tycoon helpers unlocked separately by Ads pads; ground boosters convert in place to Ads boosters (non-puzzle); the choice picker is always the last thing in a turn; Interactive/Auto run modes; genre presets from GameFlixOS V038 builds; Rewarded + navigation Interstitial policy; final decisions approve Step 6, which auto-exports the plan file; Step 7 implements the plan (Interactive only, on request).**

## 1. Scope and priority

- One workflow for TikTok Mini Games and Android. Platform (where it ships) is separate from market (geo/players); never treat TikTok vs Android as two countries or two fixed audiences.
- Default deliverable is product design: what to monetize, where, the benefit, conditions, free path, and features to add/fix. Expand into code, SDK, mediation, consent, QA, KPI/A-B tests, porting or store work only when asked. Tracking/analytics events follow the team's separate tracking doc; this skill does not specify events.
- Priority order: user's latest decision → verified facts of the game → loaded preset → shared product rules (this file + [ads rules](references/ads.md)) → platform rules → genre idea libraries.
- When a decision changes, update tables, flows and rules together; delete contradicting text. Never reintroduce a feature the user removed.
- Platform-policy claims need current official docs. An Ads icon or team config is not proof of approval.
- **Ads policy:** Rewarded (RV) with a concrete reward wherever there is real demand, plus **Interstitial only at navigation points and preset touchpoints** (rules in [ads](references/ads.md)). No banners. Interstitial is a real interstitial on every platform: **TikTok Mini Games** uses `TTMinis.game.createInterstitialAd`; **Android and other platforms** use a normal interstitial unit. Never show the rewarded unit as a no-reward ad. Questions about TikTok ads go to **An GD**.
- **User-facing language:** reply and write deliverables in Vietnamese by default (or the user's language). Fixed user questions quoted in this skill stay verbatim in Vietnamese.

## 2. Run modes

Detect the mode first.

- **Auto** only when the invocation or brief carries an explicit flag such as `mode: auto` / `Run mode: auto`. Never infer Auto from the absence of a human.
- **Interactive** otherwise (default).

### Interactive (default) — ask before each phase, then wait

- Before each phase (data inspection, analysis/proposal, implementation/source edits — Step 7, deploy, skill updates) state the outcome and scope, ask with a structured choice placed last in the turn (see §4 Step 5), then **stop and wait**: do not start the phase or ask about the next one in the same turn. Exception: the final plan + export (Step 6) is approved by answering the last open decisions in Step 5.
- One approval covers every read/edit/check needed inside that phase; do not re-ask per technical step. When done, report and ask before the next unapproved phase.
- Platform and scope-approval questions may share one batch (max 3 questions). Choosing a platform does not approve editing the game or deploying.
- Silence, elapsed time, a vague "continue", or the initial generic request never approve later phases. Change these ask/wait rules only on an explicit user instruction.
- Preset loading: detect the family yourself (§3), then ask to confirm, e.g. *"Game này thuộc dòng Merge-Launch (giống DrinkRush), áp preset này?"* Load only after confirmation.
- No matching family: ask the user to choose: (a) wait for the Game Designer to send a design and only audit/normalize it, or (b) let the skill propose a generic design labelled **"Đề xuất — cần GD duyệt"** without preset numbers.

### Auto (`mode: auto`) — scan, decide, output

- Run Steps 1–6 without stopping. Defaults when the brief is silent:
  - Platform: from brief, else **TikTok Mini Games**.
  - Revenue model: TikTok Mini Games → always **Ads-only** (no IAP on TikTok). Android → from preset, else **Hybrid**.
  - Family: detect via [preset index](references/presets/index.md) and apply it without asking.
  - No matching family: propose placements yourself following this skill's rules (§4 Step 4, ads/genre libraries) and apply them as the plan, with no "cần GD duyệt" label; QA tests the build afterwards.
  - Phase approvals: skipped; go straight to the consolidated plan.
- **Output only.** Auto produces the plan and its exported file; it never edits game source, deploys, or modifies this skill — those always need a human.
- Every Auto output starts with a trace block (format in [output](references/output.md)): run mode, detected family + confidence + reasons, preset applied, assumptions chosen (platform, revenue model). Low confidence → still apply the preset and add the note **"cần review"** (information only; it blocks nothing).

## 3. Presets (tested defaults)

Presets in `references/presets/` hold placements taken from shipped, tested GameFlixOS builds, adjusted to this skill's ads policy. When a game matches a family, the preset is the **default**: its placements, rewards, caps and numbers apply unless the user already decided otherwise. A preset's placement count replaces the 6–8 RV target.

1. Read [preset index](references/presets/index.md) and compare the game's core loop/mechanics against each family's recognition signals.
2. Pick the best match by mechanics, not by theme or title. Record reasons and confidence (high / medium / low).
3. Interactive: confirm with the user. Auto: apply.
4. Map preset IDs to the game's real objects (pads, boosters, currencies). If the game lacks something a placement needs (e.g. no currency for ×2), drop or adapt that row and say why.
5. When the user asks where a number comes from, cite the preset's source build section.

Games without a preset follow the generic design rules in §4 Step 4.

## 4. Workflow

### Step 1 — Platform

If the chat/brief does not state it (Interactive), ask exactly this with a structured choice and wait:

**Bạn muốn làm monetization cho nền tảng nào?**
1. TikTok Mini Games
2. Android
3. Cả hai

If already stated, record it and do not re-ask. For both, share the gameplay map and logical IDs, but split format, trigger, reward, conditions and config per platform row. Never port an Android design to TikTok by renaming ads. Then read [platforms and markets](references/platforms.md).

### Step 2 — Gather gameplay, source and context

Read [intake](references/intake.md). Inventory what you already have before asking. Ask for missing inputs in one short message, prioritizing:

- Gameplay video or playable showing core loop, progression, upgrades/economy, results, replay; fail/retry if the game can fail.
- Matching source build if any, plus GDD/economy config when needed. Source is not mandatory for design; do not request what you can already access.
- Game/build name, monetization goal, target market if it matters, project stage, current ads/IAP, excluded features, implementation limits.

If nothing is provided, use: "Gửi gameplay/video hoặc link playable, source đúng bản nếu có, cùng tên game, mục tiêu monet và các giới hạn cần giữ. Tôi sẽ đọc trước rồi hỏi phần còn thiếu."

Read inputs before deeper questions. Source supports logic evidence; it does not replace seeing gameplay. GDD-only or non-running source → labelled draft, not verified. Do not run unknown code to view gameplay before checking its entry point and effects.

### Step 3 — Understand and confirm the structure

Map: enter game → main action → earn/spend resources → power up/unlock → win/lose or progress milestone → claim/retry. Note what the game lacks; never invent fail/revive.

Return a short **Verified / Missing or assumed** summary: core loop, economy, progression, break points usable for RV. Classify Puzzle/Tycoon/Action from gameplay (hybrids: main branch + relevant mechanics), then run preset detection (§3). Ask the user about genre only when ambiguity changes the design.

If missing data could change rewards, free path or revenue model, ask max 3 key questions per turn (Interactive). If the user wants results now, output **"Bản nháp — chưa xác minh gameplay"** and mark each impactful assumption; never pretend to have played the build.

### Step 4 — Audit placements and design

Read [ads rules](references/ads.md). With a preset loaded, read that preset first. Otherwise read the relevant idea library: [Puzzle](references/puzzle.md), [Tycoon](references/tycoon.md), [Action](references/action.md). For in-game-currency upgrades with RV, apply [cash/Ads upgrade button](references/upgrades.md).

- Audit trigger → UI → ad request → complete/cancel/error → reward/navigation, using the statuses and evidence rules in ads.md. Config or mock is not a working ad.
- Decide the revenue model first: Ads-only, IAP-only or Hybrid. **TikTok Mini Games has no IAP: it is always Ads-only**, so this choice exists only for Android (with both platforms, IAP rows go only in the Android part). Use existing decisions; if unknown and design-changing, ask (Interactive) or use preset/Hybrid default (Auto). Compare at most two grounded options and label the recommendation as an assumption.
- **No preset:** for a full Ads-only/Hybrid design, aim for **6–8 distinct valuable RV opportunities** (demand-based, not ads per session). Do not count each skin or two buttons for one offer separately; do not pad with meaningless features; if fewer fit, explain why.
- **Preset loaded:** use the preset's placement set and numbers instead of the 6–8 target.
- IAP-only or no-ads requests: no RV; design offers from demand and economy. Hybrid: do not force 6–8 RV if it undercuts paid offers or agreed scope.
- Pick **1–3 first-priority items** when an MVP is needed; separate full design scope from implementation scope. Follow the counts and features the user fixed.
- Every new feature needs: function, location/condition, free path → RV, reward/formula/duration, expiry/reset if relevant. Non-preset numbers are **initial test config**.
- Keep a no-RV path. Never add artificial fail, energy, price hikes or cut free benefits to sell ads. **Exception:** in every non-puzzle game where the player moves a character/vehicle, recommend converting high-value ground boosters in place into Ads boosters (step on → RV plays at once, no free copy left; no trigger cap). Rules in [ads](references/ads.md#ground-boosters--ads-boosters). **Exception 2:** in walk-around tycoons, a helper bundled with a station unlock/upgrade is removed from it and unlocked separately by an Ads pad next to the station (ads-only, permanent); crew hired in an upgrade panel becomes Ads-only too. Rules in [tycoon](references/tycoon.md#helpers-unlocked-by-ads). Both exceptions apply only to games with ads (not Android IAP-only or no-ads games) and only after the tutorial; the tutorial keeps the original game logic. Do not force a two-button Win or add Home if the structure does not need it.
- **Navigation points are RV touchpoints**: Win → Continue/Next, Win → Home, Fail → Home, Settings → Home, result → Next. At each, place both:
  - a voluntary RV offer next to the normal button with a concrete reward (×2 reward, bonus item/currency, booster for the next level, revive); skip the RV if nothing meaningful can be granted, and say so;
  - an **Interstitial on tapping the navigation button**: the ad plays, then navigation proceeds. No fill, error or cooldown → navigate normally. If the player just watched an RV at this point, skip the Interstitial.

### Step 5 — Present choices and decide

Print the current-state and proposal tables before asking. Keep IDs stable. One question per open ID, max 3 valid options each, plus a short ID list so the user can answer in bulk. Never re-ask settled decisions or approve on the user's behalf.

- Whenever the user must choose (platform, open monetization decisions), use the current environment's structured choice tool: ChatGPT `ask_user_input` widget (GenUI, `single_select`/`multi_select`, 2–3 options, a concrete `free_text_placeholder`), Claude `AskUserQuestion`, or equivalent. Max 3 questions per batch.
  Example: `genui{"ask_user_input":{"questions":[{"question":"Bạn muốn làm monetization cho <Game> trên nền tảng nào?","options":["TikTok Mini Games","Android","Cả hai"],"type":"single_select","free_text_placeholder":"Ghi thêm yêu cầu về nền tảng"}]}}`
- **The picker is the last thing in the turn.** ChatGPT hides or replaces an `ask_user_input` widget as soon as the turn continues past it, so the user loses it before choosing. Therefore:
  - Finish every tool call first (reading files, playing the build, exporting the plan), then write the final message: short lead-in, tables if needed, and the widget at the very end.
  - Exactly **one** widget per turn, holding all questions of that batch. Never emit a second widget, nor ask the next step's question, in the same turn.
  - After the widget: no more text, no tool call, no next step, no "trong lúc chờ…". End the turn.
  - Never put a widget in an intermediate/progress message while work is still running (e.g. in Work/agent mode).
  - The widget is not an answer. Never treat a closed or ignored widget, silence or elapsed time as a choice, and never pick the recommended option yourself. If the user says the picker disappeared or replies without choosing, ask the same batch again as a numbered Markdown list and accept number/name/ID.
- Only if no structured tool exists in the current mode, say so briefly and use a numbered Markdown list accepting number/name/ID. Ask for names, links, source, KPIs and free text in chat, never via a picker.
- After a clear approval, finish the whole approved phase. New ideas, game edits, deploys or skill saves outside it need a separate ask.
- **Answering the last open decisions approves Step 6.** Once every open ID is decided, go straight to the consolidated plan and its export; do not ask a separate approval for Step 6.

### Step 6 — Consolidated plan

Read [output and handoff](references/output.md). Default: Vietnamese, concise, one clean version:

1. Platform, known market/goal, important gaps (Auto: trace block first).
2. Monetization table: platform, ID, screen/button/trigger, reward, conditions/limits, existing/fix/new.
3. Short description of new features/changed flows and rules for free path, expiry, cancel/error.

For both platforms, split tables or rows per platform. Add technical handoff per [technical](references/technical.md) only on request.

**Export (automatic, both modes):** right after the plan is produced, save it as one Markdown file so Dev/GD can review what was done — no extra ask. Structure, file name and location in [output](references/output.md). Then show the plan in chat and give the file path. Do not export intermediate steps, ZIPs or videos.

### Step 7 — Implementation (Interactive only)

Auto never runs this step; it ends at the exported plan.

1. After the Step 6 export has finished and the plan and file path are shown, end that same message with this structured choice (the last thing in the turn, per Step 5) and wait:
   **Bạn muốn triển khai kế hoạch monet này vào game?**
   - Triển khai toàn bộ
   - Chỉ triển khai các mục ưu tiên
   - Đợi duyệt lại
2. **Đợi duyệt lại:** stop. When the user later says "triển khai", read the exported plan file as the source of truth (including the user's manual edits) and ask the same choice again if scope is unclear.
3. **Implement exactly the decided plan** (all rows, or only the priority items). Add nothing that is not in the plan; if a row cannot be built as written, stop that row and report.
4. **Where to edit:**
   - Source repo available → edit the repo.
   - Only a bundled HTML (e.g. a playable) → never edit the original; copy it to `<name>_monet_<YYYY-MM-DD>.html` next to it and edit the copy.
   - Minified bundles break easily. If a row is too complex to change safely in the bundle, skip it, report why, and recommend doing it in source.
5. **Verify:**
   - Code check per ID: RV calls `showRewarded` with `rewardedOptIn:true, userInitiated:true` from the player action and grants only on a valid completion; Interstitial calls `showInterstitial` (TikTok provider: `TTMinis.game.createInterstitialAd` with a real ad unit ID from config; Android: interstitial unit), and navigation proceeds on every terminal status (see [technical](references/technical.md)).
   - If the build runs in demo/browser mode, exercise each placement: complete, cancel, unavailable/no fill.
   - Report a per-ID checklist (pass / fail / not testable). Simulator results do not prove real ads work; say so.
6. **Log:** append section "10. Nhật ký triển khai" to the same exported plan file (format in [output](references/output.md)), then give the user the edited file paths and the checklist.

## 5. Resume and update

- "Tóm tắt": platform, build, data checked, placements decided, open questions.
- "Chốt plan": if inputs suffice, output the consolidated plan and export it; if decisions are still open, ask them first. Never call it final-verified if gameplay was not seen or conflicting builds are unresolved; keep the draft/conditional label and list open items. Requesting a final plan does not raise the evidence level.
- "Tiếp tục": continue from current state within approved scope; do not re-ask platform or source, and do not self-approve the next phase.
- "Triển khai": run Step 7 from the latest exported plan file (Interactive only).
- On a new build/source, re-verify only the affected parts. If video and source diverge, record it and settle the applicable build before calling anything final.
