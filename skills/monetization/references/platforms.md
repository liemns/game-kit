# Platforms and markets

## Branching

| Topic | TikTok Mini Games | Android |
| --- | --- | --- |
| Goal | Ask D0/first session vs return play if unclear and impactful; do not assume every game is single-session | Ask first session vs long-term progression, retention/live ops when impactful; do not add long-term meta unasked |
| Rewarded | Concrete benefit, player choice (tap or labelled in-world pad/gate/booster), Ads label and reward visible before the action | Same principles; Continue/Next/Home stay free, and the RV offered beside them grants a concrete reward |
| Interstitial | Navigation points only; real interstitial via `TTMinis.game.createInterstitialAd`, never the rewarded unit as a no-reward ad. Gap 60 s after an RV or Interstitial, none before an RV. Questions about TikTok ads: An GD | Navigation points only; normal interstitial unit; gap 120 s since the last ad |
| Banner | Not used | Not used |
| In-world offer | Labelled Ads pad/gate/booster or helper pad showing the reward, off the mandatory route (Ads boosters keep their original spot when avoidable); entering triggers the ad with no confirm | Same |
| IAP | Not used: TikTok Mini Games is always Ads-only | When it fits the loop, audience and scope; do not add a paid shop by default |
| Economy | Place offers at needs observed in the target session; value must be felt; keep the normal path | Balance instant benefit vs long-term unlock/upgrade; do not add offline/daily unasked |

These are directions, not benchmarks or mandatory policy. For D0, first measure when players meet an offer and understand its value; more ads do not guarantee more revenue. For long sessions, do not assume good D1/D7 without data.

## Player market

- Pin country/geo, language, audience and stage only when they affect ad/IAP choice, purchasing power, UX or release conditions. Missing geo does not block a product design.
- Unknown market = "Chưa chốt"; never infer it from the requester's location. Never invent eCPM, ARPDAU, prices or conversion rates by country.
- Compare revenue only on the same platform/build/geo/cohort/period; label real data vs targets vs hypotheses.
- For both platforms, confirm per-platform goals if they differ. Share core mechanics and logical IDs; check ad availability, eligibility, reward, cap, save/reset and UI separately.

## Legacy conventions to convert

- "show inter ads" in old briefs: an Interstitial on the navigation tap (real interstitial on both TikTok and Android). If the brief points somewhere other than a navigation point, move it to the nearest one or ask.
- Old Android team presets ("level 1, 30 s gap", I→I/I→R/R→I gaps) apply only when the project fixed them; otherwise use the defaults in [ads](ads.md) (1 per level, none in the first level, gap 120 s on Android / 60 s on TikTok).
- Platform without inventory, format not integrated, or capability unverified: mark conditional; never claim real ads work from UI/mock.

## Sources to verify for implementation or policy

Use current official docs of the build's SDK and ad network. TikTok starting points: [In-App Ads](https://developers.tiktok.com/docs/en/in-app-ads), [Acceptance Testing Guidelines](https://developers.tiktok.com/docs/en/acceptance-testing-guidlines). For Android, use the official docs of the SDK/network the project chose; do not guess. Separate product rules, internal config and platform requirements.
