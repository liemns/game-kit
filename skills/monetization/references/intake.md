# Intake and game structure

## Order

1. Record the chosen platform, read available data, check build/version.
2. Request missing gameplay/playable and source, plus product info that directly affects design.
3. Review data, build the game map, ask only about unverified parts.
4. Summarize understanding before designing; never fix placements on assumed mechanics.

## What to understand (not a form for the user to fill)

| Group | Need | How to verify |
| --- | --- | --- |
| Build | Name, version/build, link or file, current/target platform | Metadata, source structure, compare with video |
| Core loop | What the player does/controls, when the payoff comes | Play the build or watch gameplay |
| Session | Time to first action, first need, completion and replay points | Observe/measure; else "unknown" |
| Win/lose | Win, fail, checkpoint, revive, retry; the game may have no fail | Check the real flow |
| Economy | Currency sources/sinks, prices, earn rate, bottlenecks, special items | Gameplay + config/code |
| Progression | Upgrades, unlocks, world/level, reset/prestige, save | Gameplay, save data, source logic |
| UI | Menus, shop, boosters, results, free space that does not block play | Build/video/screenshots |
| Current monetization | Format, trigger, reward, cap/cooldown, free path | Trace code and observe; real ads need the target build |
| Preset signals | Mechanics matching a family in [preset index](presets/index.md) | Gameplay + source |
| Goal | D0/first session, ads-only/hybrid/IAP, problems to fix, KPIs | Brief and team data |
| Limits | Excluded features, deadline/effort if relevant, SDK/store if integrating | Chat/brief; do not ask engine just to write a plan |
| Market | Geo/language/audience if relevant | Brief; never guess |

## Handling missing evidence

- Video without source: understand the experience, note limits on callback/save/config verification; product design is still possible.
- Source without gameplay: find a runnable build/path; if not observed, output a labelled draft only. Never claim gameplay was tested.
- GDD/images: confirm only what they show; never claim mechanics/SDK run.
- Offline mock ads or browser simulator: verify the simulated flow only, not ad units/no-fill/real ads.
- Source and video from different builds: state the differences and pick the applicable source; never mix values. If unknown, give rewards conditional per build.
- If tooling limits block opening/viewing/running data, state exactly what was accessed. A filename or description is not seen gameplay. Ask for the specific missing input; if results are needed now, keep the draft label. Missing geo alone does not make verified gameplay unverified.
- No fail → revive not applicable; if unclear, ask once. Do not add Home, result, daily, offline or cosmetics just because a sample game has them.
- Once data suffices, stop intake. State non-blocking gaps and move to proposals.

## Structure summary

One paragraph or short table: core loop; earn/spend; progression; end/retry; current monetization; detected preset family; missing data with direct impact. Keep the detailed audit table for the placement phase or on request.
