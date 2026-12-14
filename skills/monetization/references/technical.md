# Ads and technical QA — only when requested

## Standard: GameFlixOS ads facade

Reference implementation shipped in GameFlixOS V038 builds (DrinkRush, MotoRumble, Sushi Take Away). Use it as the handoff standard for Rewarded ads.

| Aspect | Standard |
| --- | --- |
| Entry | `showRewarded({ placement, context, onAdShown, onAdPresentationPending })` on a facade created once per game. Placement is a non-empty string, stable per offer (e.g. `swap`, `color_unlock`, `unlock:<padId>`). |
| Host | TikTok host global `__gameflixRewardedAds.show(...)`; if absent, an injected provider (e.g. Capacitor AppLovin on Android); otherwise resolve `{status:"unavailable"}`. Network label `bytedance` on TikTok. |
| Opt-in contract v2 | Rewarded request must carry `rewardedOptIn:true` and `userInitiated:true` plus a unique `requestId`; otherwise `status:"blocked"` and nothing shows. Set these only from a player choosing a reward (tap, pad entry, Ads booster or helper pad entry, gate crossing) — no-reward ads use the Interstitial path below. |
| Grantable receipt | Grant only when `status==="completed"`, `contractVersion===2`, matching `requestId` and `placement`, `definitive`, `verifiedComplete` and `didShow` are all true. A resolved promise alone never grants. |
| Terminal statuses | `completed`, `cancelled`, `error`, `unavailable`, `no-fill`, `blocked`, `discarded`, plus `rewarded-timeout` from the Ad timeout. |
| Android native lifecycle | `shown` → `rewarded` (latched, never grants alone) → `closed` = completed only if shown and rewarded; no-fill after display = error. |
| Fullscreen lease | One fullscreen ad at a time, **shared by RV and Interstitial**; a second request returns `blocked / fullscreen-busy`. |
| Ad timeout | `rewardedTimeoutSec` (reference 145 s) ends a hung request as an error, releases the lease, restores the game. |
| Pause | On `onAdPresentationPending`/`onAdShown`: pause simulation and timers, release held movement/input, pause audio/AudioContext. Resume to the prior state on terminal status. |
| Dedupe | Record the last claimed `requestId` so a repeated/late callback never grants twice. |
| CTA readiness | Use the host readiness check (Android `isRewardedReady()`, TikTok `provider.isReady()`) to show "WATCH AD" / "NO AD" / "WAIT…". |

### Interstitial (navigation points)

Gameplay calls one facade entry on every platform: `showInterstitial({ placement, respectCooldown:true })`. `placement` is the stable ID of the ad point; each platform provider picks the real unit.

| Platform | Provider | Notes |
| --- | --- | --- |
| TikTok Mini Games | Resolve in order: a host global `__gameflixInterstitialAds.show(...)` if a future host provides one (no host does yet) → `TTMinis.game.createInterstitialAd({ adUnitId })` → otherwise `{status:"unavailable"}` | Real interstitial unit ([TikTok In-App Ads](https://developers.tiktok.com/docs/en/mini-games-sdk-iaa)). Needs TikTok app 42.9.0+ and base library 0.3.0+ (TikTok's docs state both): check `TTMinis.game.canIUse('createInterstitialAd')` (or `typeof game.createInterstitialAd === 'function'`) first; unsupported → `unavailable`, navigate. Never show the rewarded unit as a no-reward ad, and never reuse `showRewarded` with `userInitiated:true` (MotoRumble V038 did this; do not copy). Questions about TikTok ads: An GD |
| Android / others | Injected provider (e.g. Capacitor AppLovin) | Normal interstitial unit |

**TikTok provider contract**

- One interstitial ad unit per game, from config (e.g. `tiktok.interstitialAdUnitId`). In TikTok's Monetization page the Interstitial placement must be created and switched to **Active** (inactive by default). Missing or placeholder ID → `unavailable`, navigate.
- Create a **new instance for every show**: `createInterstitialAd` → `onClose`/`onError` → `show()` → `offClose`/`offError` when settled. Never reuse an instance (error 11003: instance already displayed). TikTok has no `load()`/`destroy()` for interstitials.
- Pause the game (simulation, timers, input, audio) **right before** `show()`: TikTok has no shown event for interstitials. Resume on every terminal status.
- Whether `show()` resolving means the ad is on screen is **not documented: verify on a real device**; `onClose` is the only confirmed sign that the ad showed. Terminal statuses: `onClose` → `completed`; `onError({errMsg, errorCode})` or a rejected `show()` → `error` with `error_code`; errorCode **11004** (interval too short) / **11005** (play-count limit) → `{status:"skipped", reason:"platform-limit"}`, not an error; Ad timeout → `error`.
- TikTok also enforces undisclosed server-side interval/count limits (11004/11005) on top of the game's own gap.
- GameFlixOS V038 facades have **no TikTok interstitial provider** (their TikTok "ad break" reused the rewarded unit). Dev must add this provider when integrating; Step 7 adds it when implementing.

**Shared rules**

- Ad gap (shared cooldown) before an Interstitial: **TikTok 60 s** after an RV or Interstitial; **Android 120 s** since the last ad of any format (presets may override, e.g. Sushi 60 s). Stamp `lastAdClosedAt` when an ad that actually showed closes (RV: close after `onAdShown`, completed or closed early; TikTok interstitial: `onClose`, including a late `onClose` after the Ad timeout; Android interstitial: close after `onAdShown`). Failures before showing do not stamp it. Nothing gates an RV: no gap RV → RV or Interstitial → RV.
- Skipped results: `{status:"skipped", reason:"cooldown"|"fullscreen-busy"|"platform-limit", nextAllowedAt}`.
- Settles only on `onClose`, or on `onFail`/`onError` with `definitive && dismissed` (TikTok: `onError` or a rejected `show()`). Navigation proceeds on every terminal status, including skipped/unavailable/error/timeout. Never grant a reward.
- **Ad timeout** `interstitialTimeoutSec` (initial config **60 s**, TikTok and Android) from the show call to its close. On timeout: release the lease, settle as `error` and navigate to the next screen, but **keep the game paused and muted**: the ad may still be on screen. Resume only on a late close (`onClose` / close callback), the player's first touch, or the app returning to foreground. A late close after the timeout only stamps the ad gap; it never navigates again.

### Simulators and mocks

- A browser simulator (e.g. SpinClash `web-ad-simulator.js` with its own `RewardGate`, 65 s timeout) or an offline mock dialog (Sushi Offline "Finish/Cancel") is **valid for playable/offline builds**.
- Interstitial mock for playable/offline builds: a dialog "Interstitial (mock)" with **Close** and a **Simulate error** button; both paths must navigate. QA labels it "flow only".
- A release build must plug a real SDK provider into the facade (or an equivalent gateway honoring the same contract). Never ship the simulator path as the only provider; on TikTok it returns `unavailable` for every request.
- A custom gateway is acceptable if it keeps: completion-only grant, per-request ID, eligibility re-check before grant, one ad at a time, timeout, pause.

## Request and callback

- One active request with ID, placement, context/target and valid build/session. Block double taps and concurrent ads. Completion must belong to the same request and a still-eligible target.
- Distinguish show/impression from full view. Reward only on valid completion; early close/error is not completion.
- Resolve near-simultaneous error and close into one consistent terminal result; never navigate on error and also grant on a late callback. Fulfil once per request.
- Set load/show timeouts per the real SDK. If a callback is missing, check ad lifecycle; never resume gameplay behind a still-visible ad. Once the ad is confirmed gone, release locks, restore UI, allow retry/continue. Document any late-completion reconciliation policy explicitly.
- No fill/error before show: no reward, no progress loss. Log cancel, no-inventory, error and timeout separately.

## Pause and resume

- Snapshot before the ad: running or paused/popup, timers, input, buffs, auto mode, audio.
- While the ad shows, stop simulation/timers and lock input; pause/mute audio per SDK; buffs do not expire.
- On return, restore the valid prior state. Do not close a lose popup or auto-resume a game that was already paused. Clear held input to avoid unintended movement/shooting.
- Handle background/foreground, focus loss, world/rebirth/target change, app kill or save during an ad. Never apply a reward to a target that was reset.

## Save and QA

- Separate ownership from one-run trials; save the right item/level; never confuse unlock with completion. Grant and mark-claimed atomically so retries/duplicate callbacks cannot double grant.
- Test: complete, cancel, load/show error, no fill, timeout, double tap, duplicate/late callback, pause/background, reload, cap reached, max tier, target changed, offline network.
- Interstitial: navigation happens on complete, close, skip (cooldown), no fill, error and timeout; skipped right after an RV at the same point; no reward ever granted.
- TikTok Interstitial: `canIUse('createInterstitialAd')` false → navigate, nothing shown; close → navigate; `onError` / rejected `show()` → navigate; 11004/11005 → `skipped` (`platform-limit`), navigate; Ad timeout (60 s) → navigate, game stays paused/muted until a late close, a touch or foreground, never stuck; double tap → one ad only; a new instance per show, no 11003; no reward ever; 60 s gap after an RV or Interstitial, no gap before an RV; the Interstitial placement is Active in TikTok's Monetization page; tested inside real TikTok (app 42.9.0+, base library 0.3.0+), not only a simulator.
- In-world pads/gates: entering fires once; standing still does not re-fire; leaving re-arms; the object/player continues normally on cancel.
- Ads boosters (converted ground boosters): no free copy remains anywhere; step on → RV starts with no confirm and gameplay pauses; complete → exactly the original effect, then original despawn/respawn; cancel/no fill/error → no effect, booster stays, re-arms only after leaving; no trigger cap, every new entry fires an RV; unavoidable spots were moved beside the route.
- Helper Ads pads (walk-around tycoon): station unlock/upgrade no longer spawns a helper and keeps its other effects; pad appears next to the station once built; step on → RV with no confirm; complete → one permanent helper saved across reload; next helper pad appears at the same spot until the original helper count; cancel/no fill/error → no helper, pad stays, re-arms only after leaving.
- Tutorial: boosters stay free, helpers come with stations and no Ads boosters/helper pads appear until the tutorial ends; from the first post-tutorial moment the Ads rules apply.
- IAP: pending/cancel/error, receipt/transaction per real SDK, one-time fulfilment, entitlement restore, separate test/live environments.
- Test per build/platform/SDK; a mock verifies only the simulated flow. Never claim real ads verified from an offline HTML.
- Tracking/analytics events: follow the team's separate tracking doc; this skill does not specify events.
