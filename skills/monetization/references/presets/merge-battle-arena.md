# Preset: Merge-Battle Arena (source: SpinClash Booster UI playable)

Loop: "SPIN-MERGE ARENA" — merge spinning tops on a board, buy tops with coins, start an auto-battle duel in rotating arena rules; boss every 5 levels. Rewards: coins, gems, boss chests, daily missions, leaderboard. Revenue model: Ads-only (gems also spendable). Placement count: 7 RV + 1 Interstitial. Every RV placement costs **1 ad** (`adsConfig` = 1 for all).

| ID | Trigger | Reward | Conditions / caps | Free path | UI |
| --- | --- | --- | --- | --- | --- |
| `buy_top` | Tap "Free Top" (action bar next to Buy Top) | Top at level `1 + floor((stage-1)/10)` in the first free slot | Idle phase, free slot, no drag/merge; "FULL" when board full. No count cap | "Buy Top" for escalating coin price | `Free Top` + ad badge |
| `highest_top` | Tap the floating ghost top shown on an empty slot while idle | Top at the player's highest level | Same as buy_top. Unlimited | Manual merging | Ad badge + "0/1" |
| `shop_special` (progress key `shop_<blaze\|frost\|volt>`) | Shop popup → ad button under a Special Top | Special top (Blaze fire / Frost slow / Volt chain lightning) at `max(1, highestLevel-1)`; closes modal | Board not full. Unlimited | Gems: Blaze 15, Frost 20, Volt 30 | "0/1" / "FULL" |
| `arena_unlock` | Arenas popup → ad button on a locked arena | Permanent arena theme, auto-selected | Idle phase; 3 lockable arenas (stadium, volcano, grid); plaza free. Ads are the only unlock path | Free arena | "0/1" |
| `prepare_buff` | Tap or drag a top onto a glowing boost tile (3 per round) | One-battle buff on that top: Damage +25%, Speed +20%, or HP +30% (+12% size) | Each tile once per round; one of each kind per top; tiles regenerate on return to idle. Failure rolls back the drag | Fight without buff | Tip "Tap a boost tile to power up your strongest top." |
| `result_gems` | Result popup → "+2 gems" button | +2 gems | Once per result | Base result | `+2 gems` |
| `result_coins_x2` | Result popup → "CLAIM N" ad button | Battle coins paid a second time (shown as ×2 total) | Once per result | Base coins always paid immediately | `CLAIM N` + coin icon |
| `result_next` (Interstitial) | Tap Next/Continue on the Result popup; ad plays, then back to the board | None | Once per battle result; skipped if `result_gems` or `result_coins_x2` was just watched; shared cooldown TikTok 60 s / Android 120 s; none after the first battle | — | Real interstitial (TikTok `createInterstitialAd` / Android `showInterstitial`) |

Ads behavior: game loop frozen while the ad shows ("Watching ad…"), audio paused. Timeout 65 s → not completed ("Finish the ad to receive the reward."). Eligibility re-checked before grant ("Reward cannot be added right now."). Unavailable → "Reward ad unavailable. Try again later."

## Differences from source build

- `result_gems` automatic pre-result variant (`endgame_auto`) exists in code but is unreachable; preset keeps only the button.
- Build uses its own `RewardGate` with only a browser simulator provider — valid for playables; release builds must plug a real SDK provider (see [technical](../technical.md)).
- Coin price base/step for Buy Top not resolved from source; take from the game's config.
- `result_next`: not in the source build (no interstitial there); added by the skill's navigation-point rule. Its `RewardGate` has no interstitial path, so wire the facade's `showInterstitial` for it, with the TikTok `createInterstitialAd` provider (see [technical](../technical.md)).
