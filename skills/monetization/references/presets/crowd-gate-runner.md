# Preset: Crowd/Gate Runner (source: Army Blitz / Army Runner, historical)

Loop: collect units → choose +/× gates → power up → fight an army/boss. Classify by real gameplay; do not merge shooting variants just because of theme or shared source. Revenue model: Ads-only (TikTok); Ads-only or Hybrid (Android). Placement count: up to 9 (pick the rows whose mechanic exists).

## Evidence level

- Values come from conversation decisions and assistant reports retrieved 02/12/2026. Army_Blitz_Full_Playable.html and Army_Runner_Full_Playable.html were not re-audited; treat rows as decided defaults, not verified build behavior.
- No revenue data for these games; do not rank placements by revenue or borrow ROAS from Zombie Assemble or changes from Blastforge Rush.

## Placements

| ID | Trigger / need | Default (from history) | Must still map to the game |
| --- | --- | --- | --- |
| `runner_start_units` | Before Play, wants a strong start | Extra Units +50% starting units, 1/run | Unit base, rounding, run scope, applied once, normal Play path |
| `runner_vip_choice` | Comparing three options | Blitz: strongest booster card needs Ads, other two free. Runner: strongest of three frames tagged VIP · Ads | Cards vs gates; compare real value by state; a normal choice remains; Ads label before acting |
| `runner_reroll` | Booster set does not fit | Ads rerolls the set and recomputes the VIP card; cancel keeps the old set | Snapshot old set, change only on completion, limits, no-valid-set handling |
| `runner_road_booster` | Needs units/power while running | In-world booster models on the road instead of HUD buttons | Reward type, visible in advance, labelled zone, not blocking the lane; no cap and no extra cooldown, respawn per the original game ([ground boosters](../ads.md#ground-boosters--ads-boosters)) |
| `runner_boss_booster` | Short on power at the final fight | Max two items at the two edges; rotate ×2 Army, +50 Units, Slow Motion −25%, Boss HP −33% | Spawn condition, useful reward, slow duration, HP base (max vs current, clamp, can it kill), cap and type mix |
| `runner_upgrade` | Long-term power | +5 Levels via the [cash/Ads button](../upgrades.md) | Verify per stat: N, price, cap, save/reset |
| `runner_result_bonus` | Won, wants more coins | ×3 Coins | Define total vs bonus, normal claim, no double claim, do not multiply unfit items |
| `runner_revive` | Lost, wants to keep progress | Revive requested in the reference change set | Game must have fail; position, units/HP after revive, cap, booster cap reset or not, normal retry |
| `runner_checkpoint_bonus` | Rest point in a long run | Optional RV with a concrete reward at a real checkpoint (e.g. +units or a booster) | Verify a real checkpoint exists; never trigger mid-action |
| `runner_checkpoint` (Interstitial) | Tap continue at a real checkpoint | Interstitial, then the run continues; skipped if the checkpoint RV was just watched | Verify a real checkpoint with a continue button; shared cooldown TikTok 60 s / Android 120 s; Real interstitial (TikTok `createInterstitialAd` / Android `showInterstitial`) |

Do not count the same booster on road and at the boss as two independent opportunities if it is one offer in two places. Do not force every row.

## Layout and lifecycle

- Small models with type color/icon, Ads label and readable benefit before choosing; max two models at once is the Blitz example. Keep a clear movement lane; edge items only when visible and reachable on purpose.
- Ads zones are separate from mandatory lanes and normal choice zones. Entering a labelled zone triggers the ad; the player must leave and re-enter before the next trigger, and standing on an item never re-opens the ad. Cancel/error/no-fill: no reward, no cost in coins/units, previous choice kept, no per-frame retries.
- Adjacent gates/frames: one choice per cluster for the whole squad by control position; extra unit models or one drag never select multiple frames.
- If the squad uses representative models, count real units for rewards/gates/boss. The old 8 columns/100 models limit is a render optimization, not a monetization cap.
- Pause gameplay and buff timers during ads; resume the same state. One ad at a time; never queue.
- Road boosters: no shared cooldown, no per-type cooldown and no per-run cap; each booster respawns per the original game's rules (the historical Blitz 10 s cooldown is dropped). `runner_boss_booster` keeps its own cap and type mix.
- Hide/disable offers once the boss is dead or the reward is useless. A late callback never revives the boss or flips a finished result.

## Value balance

- Gates on real unit count N at that point: +a → N+a, ×m → mN; × gain is (m−1)N; break-even a = (m−1)N. Compare at start/middle/end of run and on chosen paths; never balance the whole game on one N.
- Rate VIP cards by win chance/boss kill time, damage, survival and real build conditions; the biggest printed number is not always strongest.
- Evaluate stacking: start units + × gates + ×2 booster + HP cut can make bosses trivial even if each offer is fine alone. Keep a fair no-RV win chance; never raise HP/prices or create fails to sell ads.
- Prioritize offers by visible need and reach in the first session. Call a placement effective only with data for that game/build.

## Using it on a new game

Map run, economy, gates, real units vs models, cards, boss and results. Pick fitting rows, mark existing/fix/new/unverified, state reward and reason. Use the cash/Ads button for upgrades and test affordable, short, exactly-equal price, MAX, cancel/error and post-reward refresh.

## Differences from source history

- Checkpoint: Interstitial on the continue tap (`runner_checkpoint`) plus the optional `runner_checkpoint_bonus` RV.
- Historical "step on it by accident" placement tests are not reusable; zones must be labelled and intentional.
