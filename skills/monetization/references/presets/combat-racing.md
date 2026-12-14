# Preset: Combat Racing (source: GameFlixOS MotoRumble V038)

Loop: 3D motorbike race; punch or use weapons on rivals (melee: bat, wrench, pan, chain, nunchucks, stop sign, sledgehammer; guns: pistol, shotgun); pickups include weapons and a 10 s shield; top-3 finish clears the level. Menu is a 3D garage where the rider drives onto pads to equip helmet colors and weapons. Revenue model: Ads-only. Placement count: 5 RV + 1 Interstitial.

| ID | Trigger | Reward | Conditions / caps | Free path | UI |
| --- | --- | --- | --- | --- | --- |
| `color_unlock` | **In-world**: drive onto a locked helmet-color pad in the garage (re-arms after leaving); selecting a locked color in UI also triggers | Permanent helmet color, saved | 10 colors; first color free; 1 ad per color. No cooldown | Free color | Pad "Watch Ads"; overlay "WATCHING VIDEO" |
| `weapon_unlock` | **In-world**: drive onto a locked weapon pad | Permanent weapon: melee after **1 ad**; pistol and shotgun after **3 ads each** (progress saved between views) | Fists always free | Fists (race weapon pickups are now Ads boosters, see `race_pickup_ads`) | "Watch Ads" / "Equip" / "Equipped" |
| `race_pickup_ads` | **In-world**: drive onto a shield or weapon pickup on the track; RV starts at once, no confirm | Exactly the original pickup: 10 s shield, or that weapon for the race | No cap, no extra cooldown; pickup despawns/respawns per the original race rules; unavoidable spots moved beside the racing line ([ground boosters](../ads.md#ground-boosters--ads-boosters)) | None (fists) | Pickup model + Ads icon + reward |
| `wipeout_revive` | Popup on player crash/knock-off (not while shielded) | Revive in place: back on the bike at the crash point, keeping position/progress | One ad at a time; offer per crash. Skip → normal respawn ("Tap any button to sprint back") | Normal respawn | "Xem ads hồi sinh tại chỗ" + Ads icon, skip button |
| `level_complete_x2` | Results panel after a top-3 finish, next to Next | ×2 level reward (cash/currency of the game) | Once per cleared level. Requires a level reward; if the game has none, drop this row and say so | Next with normal reward | "Xem ads ×2 tiền thưởng" + Ads icon |
| `level_complete` (Interstitial) | Tap Next on the results panel; ad plays, then the next level loads | None | Once per cleared level; skipped if `level_complete_x2` was just watched; shared cooldown TikTok 60 s / Android 120 s | — | Real interstitial (TikTok `createInterstitialAd` / Android `showInterstitial`) |

Ads behavior: game paused, native audio paused, AudioContext suspended while the ad presents. Grant requires a matching completed receipt and dedupes on the last claimed request.

## Differences from source build

- `wipeout`: V038 fires an RV call automatically on every crash with no reward, mislabelled `userInitiated:true`, no cooldown. Preset **removes** this ad on both platforms: a crash is mid-race, not a natural break, so no Interstitial there. A crash offers only the voluntary `wipeout_revive` RV; skipping it respawns normally with no ad.
- `level_complete`: V038 fires automatically when results open, no reward. Preset keeps it as an Interstitial on the Next tap and adds `level_complete_x2`. On TikTok the source build showed this ad via the rewarded unit with no reward; the preset uses the real TikTok interstitial.
- `level_transition`: V038 has a disabled, unreferenced interstitial config; superseded by `level_complete`.
- Web preview simulates a 3 s ad for color/weapon/wipeout; valid for playables only.
- `race_pickup_ads`: V038 shield and weapon pickups are free; the preset converts them in place into Ads boosters per the ground-booster rule.
