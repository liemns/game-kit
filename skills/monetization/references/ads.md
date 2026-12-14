# Ads rules and audit

## Policy

- **Rewarded (RV)**: voluntary, concrete reward, wherever there is real demand.
- **Interstitial**: only at navigation points (Win → Continue/Next, Win → Home, Fail → Home, Settings → Home, result → Next) and preset touchpoints. Never anywhere else (mid-gameplay, app open, random timers).
- No banners.
- Interstitial per platform:
  - **TikTok Mini Games**: a real interstitial via `TTMinis.game.createInterstitialAd` (see [technical](technical.md)). Never show the rewarded unit as a no-reward ad in its place.
  - **Android / other platforms**: a normal interstitial.
  - No reward is ever granted for an Interstitial. Questions about TikTok ads go to **An GD**.
- A navigation point carries both: the RV offer with a reward next to the button, and the Interstitial on tapping the button.

## Rewarded

- Show the real benefit before the action, with a clear Ads label/icon on both TikTok and Android. Keep the base path and base reward available without RV.
- RV opens from a player choice. Accepted triggers:
  - Tapping a button/offer.
  - **In-world triggers**: walking/driving onto a labelled Ads pad, Ads booster (see [Ground boosters](#ground-boosters--ads-boosters)) or helper pad (see [tycoon](tycoon.md#helpers-unlocked-by-ads)), or a launched object crossing a labelled Ads gate (moving gates included). Entering the zone counts as opting in; the ad starts immediately with no confirm step. The trigger fires once per entry/crossing and does not repeat while the player stays on the pad. Keep pads visibly labelled (Ads + reward) and off the mandatory route (Ads boosters: keep the original spot when avoidable, see their section); no extra cooldown is required unless the preset or user sets one.
- Grant exactly the advertised reward once, only after a valid completion. Cancel/error/no-fill grants no bonus and never removes free rewards or existing progress.
- Timed rewards only tick while gameplay runs; ads/pause/background do not consume them. Picking up more items must not shorten an active buff; define stacking (add duration, refresh, or blocked while active).
- Boosters in stock use stock logic. If ads-to-use at zero stock is chosen, one completed RV activates that booster once; do not convert every game to start at zero.
- Define cap/reset scope explicitly: per run, level, day, account or revive. Do not reset caps on revive unless decided.

## Ground boosters → Ads boosters

Applies to every genre where the player moves a character or vehicle through the level (walk-around tycoon, action, runner, racing…); **not puzzle**. Applies to preset games too: a preset row that already covers a booster follows the preset; any ground booster a preset does not cover follows this section. Not for Android IAP-only or no-ads games.

- **Tutorial:** do not touch it. During the tutorial boosters stay free and behave as in the original game; the conversion starts once the tutorial ends. A game with no clear tutorial applies the rules from the start.

- **What:** boosters the game places on the ground/road as free pickups. The skill recommends converting them **in place** into Ads boosters: the same booster at the same spot now needs an RV. Do not keep a free copy next to an Ads copy; there is only one booster.
- **Free benefit is removed on purpose.** This is one of the two exceptions to "keep the base reward available without RV" and "never cut free benefits" (the other: [helpers unlocked by Ads](tycoon.md#helpers-unlocked-by-ads)). A booster only makes a level easier; if the level cannot be cleared without one, report it to GD as a level-design bug, do not keep the booster free because of it.
- **Which boosters:** convert the high-value types (power/speed/shield/weapon/multiplier…). Leave small pickups (loose coins, small heal…) free.
- **No cap:** every entry onto an Ads booster plays an RV, in every genre including tycoons without levels. Frequency is limited only by the original booster's spawn/respawn rules.
- **Trigger:** walking/driving onto the booster starts the RV immediately, no confirm step (the in-world trigger rule above). Gameplay pauses during the ad.
- **Label:** Ads icon + the booster's reward visible before the player reaches it.
- **Position:** keep the original spot when the player can steer around it. If it sits where the player cannot avoid it (single lane, narrow corridor, chokepoint), move it beside the route.
- **After completion:** grant exactly the original booster effect; the booster then disappears and respawns following the original game's rules. No extra cooldown.
- **Cancel / no fill / error:** no effect, the booster stays where it is; the player must leave and re-enter to trigger it again; never retry every frame.
- **Run modes:** Interactive: put the conversion in the proposal table as the recommended option for the user to decide in Step 5. Auto: apply it in the plan as a decided row; QA tests it afterwards.

## Interstitial

- Trigger: the player taps the navigation button → the ad plays → navigation proceeds when it closes. Preset exceptions are listed in each preset (e.g. Sushi `unlock_ad_break` fires automatically after a cash purchase).
- Never while the player is controlling the game or right after a new gameplay starts.
- No fill, error, not ready or cooldown active → navigate immediately; never block progress.
- If the player just completed an RV at the same point, skip the Interstitial for that tap (the shared cooldown already covers it).
- Defaults when no preset applies: max **1 per level/result**, **none in the first level**.
- Ad gap before an Interstitial (shared cooldown):
  - **TikTok Mini Games: 60 s** after an RV or an Interstitial.
  - **Android / others: 120 s** since the last ad shown (any format).
  - The gap starts when the previous ad closes, and only if it actually showed: a completed or early-closed RV counts; no fill or an error before showing does not.
- Nothing gates an RV: no gap RV → RV or Interstitial → RV on any platform.
- Preset numbers override these defaults for matching families.

## Pacing

- Only one fullscreen ad at a time; never auto-queue the next ad after one closes.
- RV is never blocked by the Interstitial cooldown. Mechanic cooldowns (e.g. a pad recharging) are separate from ad gaps and from per-scope caps; write each explicitly.
- Preset numbers are defaults for matching families. Outside a preset, new numbers are initial test config, not universal defaults. Never drop a limit the user already fixed.

## Missing inventory

| Action | No fill / not ready / error | Closed early |
| --- | --- | --- |
| Navigation with Interstitial | Navigate, never block progress | Navigate when the ad closes |
| Claim RV reward | Keep state, no bonus, show "unavailable", keep normal path | No bonus, return to normal play |
| Revive RV | Keep popup while valid; allow retry / normal respawn / exit per game | No revive; keep valid options |
| Unlock RV | No money or progress lost, stays locked; keep normal unlock path if designed | Stays locked |
| In-world pad/gate RV | Object/player continues normally; pad re-arms after leaving | Same |

Never just hide the Ads icon so a reward button looks free. When ads are unavailable, show an unavailable state or disable the offer; do not change a button's function misleadingly.

## Audit statuses

| Status | Evidence | Valid decisions if not settled |
| --- | --- | --- |
| Correct | Real flow matches design; note SDK verification level | Keep, do not re-ask |
| Different logic | Exists but differs from design/decision; show both | Fix / Keep / Later |
| Config only | Config/handler/hook exists, no gameplay call seen | Wire up / Keep / Later |
| Can add | Attach point exists, monetization missing | Add / Later |
| Missing component | Needs a base feature; describe effort/scope | Add feature / Later |
| Off-policy | Interstitial outside navigation/preset points, banner, or a no-reward ad sent with `userInitiated:true` | Move to a navigation point / Fix flags / Remove |
| New proposal | Fitting idea not in the game | Add / Later |
| Unverified | Behavior evidence missing | Request the exact missing data or leave open |
| Not applicable | Game lacks the conditions | Do not ask |

Audit table: ID, platform, placement/trigger, current state with file/function/screen/build, status, proposal. Keep IDs stable; map the game's own IDs instead of renaming code. Config or UI screenshots are not proof that the SDK shows ads.

### Evidence for GameFlixOS builds

For builds using the GameFlixOS ads facade (see [technical](technical.md)), a placement is **wired** when gameplay calls `showRewarded({placement, context:{rewardedOptIn:true, userInitiated:true}})` from the trigger and grants only on a matching completed receipt. An Interstitial is **wired** when the navigation tap calls `showInterstitial`, the platform provider uses a real interstitial unit (TikTok: `TTMinis.game.createInterstitialAd` with a real `adUnitId` from config; Android: the interstitial unit), and navigation proceeds on every terminal status. A label → placement map, a disabled policy object, or a missing/placeholder TikTok `adUnitId` alone is **Config only**. A TikTok build that still shows the rewarded unit as a no-reward ad at a navigation point is **Different logic**; propose switching to the real interstitial (a no-reward ad sent with `userInitiated:true` stays **Off-policy**). A browser simulator or offline mock dialog verifies the flow only, not real ads.
