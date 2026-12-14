# Puzzle — idea library

Check core mechanic, solve conditions, time/moves/lives if any, boosters, level selection, win/fail/retry. Do not assume a timer, Home or separate Win screen. Use [ads rules](ads.md) for format, free path and errors. For merge/launch puzzles check [Merge-Launch preset](presets/merge-launch.md) first.

| Sample ID | Attach point | Conditional design |
| --- | --- | --- |
| pz_win_continue (P1) | Win → Continue | RV next to Continue: ×2 level reward (or a free booster for the next level if the level grants no reward). Interstitial on tapping Continue |
| pz_win_home (P2) | Win → Home if present | RV next to Home: ×2 level reward or a booster saved for the next session. Interstitial on tapping Home; do not force adding the button |
| pz_lose_continue (P3) | Fail → continue | RV restores time/moves/lives when needed; keep Retry/Home or the normal path |
| pz_lose_home (P4) | Fail → Home if present | RV next to Home: a booster/extra moves for the next attempt. Interstitial on tapping Home |
| pz_settings_home (P5) | Settings → Home if present | RV in the leave dialog: small bonus for the next session (skip if nothing meaningful). Interstitial on tapping Home |
| pz_booster_{type} (P6) | Use booster | Stock/free path, and RV use-now at zero stock if chosen; check usable state |
| pz_idle_hint (P7) | Idle → booster hint | UI hint only, not a separate RV placement; never opens an ad itself |
| pz_home_unlock_level (P8) | Pick a locked level if present | RV unlocks an allowed level; separate unlock from completion; decide at Home or on entry |

- A new result panel clarifies result/reward/retry; do not force exactly two buttons.
- Time-out continue: legacy formula `min(100 s, level default time)` only when it fits and is chosen; not for timer-less puzzles. Out of moves/lives: define the real amount restored and board state.
- Fix revive/continue count per level/run, behavior at cap, and whether the board is kept or reset. Never default to unlimited or 3.
- Idle hand at 15 s is a reference test value. Point only at visible valid boosters, prefer Hint; hide on interaction/pause/popup/ad. Never count it as a new RV.
- RV unlocks must respect level order, tutorial, difficulty and save; no progression bypass unless decided.
- Extra opportunities only when they fit the loop: extra moves, undo, hint, shuffle, helper tools, result bonus, trying a new mechanic. Do not count each booster of one offer as separate opportunities.
