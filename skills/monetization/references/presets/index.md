# Preset index — family detection

Match by mechanics observed in gameplay/source, never by theme or title. A game matches when it has the **required** signals; supporting signals raise confidence.

| Family | Source build | Required signals | Supporting signals | File |
| --- | --- | --- | --- | --- |
| Merge-Launch | GameFlixOS DrinkRush V038 | Player aims/launches items into a play area; same-tier items merge into higher tiers | Overflow/safety line fail; next-item preview; boosters next to the play area; stage goals/orders | [merge-launch.md](merge-launch.md) |
| Combat Racing | GameFlixOS MotoRumble V038 | Vehicle race with combat against rivals (hit/KO); placement-based finish | Weapons/pickups, shield; crash/wipeout + respawn; 3D garage where the rider drives onto pads to equip | [combat-racing.md](combat-racing.md) |
| Merge-Battle Arena | SpinClash Booster UI | Merge units on a board, then auto-battle them in an arena | Buy unit with coins; shop specials with gems; arena themes; pre-battle buff tiles; result screen with coins/gems | [merge-battle-arena.md](merge-battle-arena.md) |
| Walk-around Tycoon | Sushi Take Away Offline | Player character walks a 3D shop/restaurant, serves and collects cash; floor pads build/unlock stations | Upgrades/crew hires, decor, outfits, timed boost spots, area expansions, packs | [walk-around-tycoon.md](walk-around-tycoon.md) |
| Crowd/Gate Runner | Army Blitz / Army Runner (historical) | Run forward collecting units through +/× gates, then fight a boss/army | Booster cards (VIP choice), road boosters, result coins, upgrades | [crowd-gate-runner.md](crowd-gate-runner.md) |

## Confidence

- **High**: all required signals verified in gameplay or source.
- **Medium**: required signals seen but one is only inferred (e.g. from GDD or code without gameplay), or the game is a hybrid with a dominant matching loop.
- **Low**: partial match. Auto: apply and add the note "cần review" (information only). Interactive: say so in the confirmation question.
- Two families match: choose the one covering the main loop; borrow individual rows from the other only if the mechanic exists, and list them.

## Applying a preset

- Preset placements, rewards, caps and numbers are defaults. User decisions override them.
- Map each row to the game's real objects. Drop/adapt rows whose prerequisite is missing (no currency, no fail, no garage) and record why in the plan.
- Each preset has a "Differences from source build" section: the preset already applies the ads policy (Interstitial only on navigation/preset touchpoints, truthful opt-in flags); do not reintroduce the source behavior.
