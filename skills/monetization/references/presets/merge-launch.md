# Preset: Merge-Launch (source: GameFlixOS DrinkRush V038)

Loop: aim and launch drinks up a tray; equal tiers merge (max tier 9); fulfil customer orders to clear stages across cafe themes; stage fails when drinks pass the safety line ("BAR OVERFLOW!"). Source build has **no currency wallet**. Revenue model: Ads-only. Placement count: 4 RV + 1 Interstitial.

| ID | Trigger | Reward | Conditions / caps | Free path | UI |
| --- | --- | --- | --- | --- | --- |
| `swap` | Tap SWAP booster (right of the safety line) | Swap held item's tier with the next item | Play state only, no modal, no pending ad, a held item exists ("Wait for the next drink to swap."). No count cap | Normal play | `SWAP` + Ads icon; toast "Swap activated!" |
| `sweep` | Tap CLEAN booster (left) | Remove every non-held item of tier ≤1 ("TRAY CLEARED!") | Small items present ("No small drinks to sweep yet."). No cap | Normal play | `CLEAN` + Ads icon |
| `upgrade_gate` | **In-world, automatic on crossing**: a labelled gate oscillates in front of the launch line; a launched item of tier <9 crossing it freezes and the RV starts | +1 tier on that item ("Drink upgraded!") | Tier <9, same stage, one ad pending. Every crossing can trigger. No per-level cap | Cancel/unavailable → item continues un-upgraded ("Ad cancelled. Drink continues.") | Gate art with "UPGRADE GATE +1" and Ads label |
| `win_bonus` | Win screen button, next to normal continue | ×2 the stage reward | Once per stage clear. Requires a stage reward: if the game has no currency/reward (as V038), grant 1 free Swap or Sweep charge for the next stage instead and mark it as an adaptation | Normal continue, win already saved | "Xem ads ×2" with Ads icon |
| `win` (Interstitial) | Tap Continue/Next on the win screen; ad plays, then the next stage loads | None | Once per stage clear; skipped if `win_bonus` was just watched; shared cooldown TikTok 60 s / Android 120 s | — | Real interstitial (TikTok `createInterstitialAd` / Android `showInterstitial`) |

Ads behavior: physics and input suspended during the ad; BGM paused. Messages: cancel → "Ad cancelled. No reward given."; unavailable → "Ad unavailable. Please try again."; level changed during ad → no grant.

## Differences from source build

- `win`: V038 auto-plays a no-reward video 0.6 s after stage clear, bypassing the facade cooldown/lease. Preset keeps it as an Interstitial on the Continue/Next tap, through the facade, and adds the voluntary `win_bonus` RV. On TikTok the source build showed this ad via the rewarded unit with no reward; the preset uses the real TikTok interstitial.
