# Action — idea library

Check combat/run/collect actions, power growth, boss/rounds, fail/retry, claim, shop, world/rebirth if any. Never add revive to a game without fail. Use [ads rules](ads.md) for player choice and ad handling. Check presets first: [Combat Racing](presets/combat-racing.md), [Merge-Battle Arena](presets/merge-battle-arena.md), [Crowd/Gate Runner](presets/crowd-gate-runner.md). For cash/Ads upgrades read [upgrades](upgrades.md).

| Sample ID | Opportunity | Decide from the game |
| --- | --- | --- |
| boss_timeout_continue | Boss timer out → RV keep fighting | Boss HP/state, extra time, optional buff, cap, retry/exit branch |
| road_claim_double | Normal claim / RV ×2 | Base resource, ×2 formula, claim point, no double claim |
| ground_booster_ads | Free ground/road booster converted in place to an Ads booster (step on → RV, no confirm) | Which booster types are high-value, original effect/respawn, avoidable spot or move aside, no trigger cap; see [ads](ads.md#ground-boosters--ads-boosters) |
| power_boost_x2 | Temporary power RV | Real stat buffed, multiplier, duration, stack/refresh |
| auto_10m | Auto-play RV if needed | What auto does, real duration, on/off/expiry; ID does not force 10 min |
| training_unlock | Unlock training zone/tier | Progression condition, normal unlock path, tier order, save/reset |
| laser_shop | Try/unlock weapon | Map to the game's item, trial vs ownership, equip and conditions |
| cosmetic_hat / cosmetic_cape | Optional cosmetic | Only if the game needs it; one-run trial differs from permanent unlock |
| daily_x2 | Daily reward ×2 if daily exists | Real reward, daily reset, unique items; do not add daily |
| level_end_bonus | Result → Next after a completed milestone | RV next to Next: ×2 result reward. Interstitial on tapping Next |
| result_home_bonus | Result/Fail → Home if present | RV next to Home: bonus currency or a power boost for the next run. Interstitial on tapping Home |
| settings_home_bonus | Settings → Home if present | RV in the leave dialog: small bonus for the next run (skip if nothing meaningful). Interstitial on tapping Home |

Historical idea source: Laser Hero (no sample HTML; rows are ideas, not evidence of a build).

Claim ×2/Training pads: a separate labelled zone showing the benefit; entering triggers once, standing still does not repeat. Keep it off the mandatory route.

With run/world/rebirth caps, state the scope. Boss +60 s or 2-minute boosts are test values when proposed, not defaults; do not carry a sample game's minimumLevel/cooldown into a new game unless a preset applies.
