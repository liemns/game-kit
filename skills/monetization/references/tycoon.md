# Tycoon — idea library

Check produce/collect → serve/sell → earn → hire/upgrade/expand, bottlenecks and in-session milestones. Do not assume staff, prestige, offline or daily. Use [ads rules](ads.md) for triggers and free path. For walk-around restaurant/shop tycoons with floor pads, load the [Walk-around Tycoon preset](presets/walk-around-tycoon.md) first.

| Sample ID | Opportunity | Decide per economy/game |
| --- | --- | --- |
| monet_cash | Instant extra cash | Based on income or a fitting upgrade price, unlock point, free sample if chosen |
| monet_turbo | Multiply activity income | Which income, duration, stacking; distinct from instant cash |
| ground_booster_ads | Free floor booster/pickup converted in place to an Ads booster (walk on → RV, no confirm) | Which booster types are high-value, original effect/respawn, avoidable spot or move aside, no trigger cap; see [ads](ads.md#ground-boosters--ads-boosters) |
| helper_unlock_ads | Helper bundled with a station unlock/upgrade becomes a separate Ads pad next to the station (walk-around tycoons only) | Which stations bundle helpers, helper count per station, original upgrade logic kept; see [Helpers unlocked by Ads](#helpers-unlocked-by-ads) |
| boost_staff_speed | Staff speed boost | Target, visible effect, duration, button/pad |
| boost_gold_customer | VIP customer | Eligible customers, extra cash/speed, count or duration, behavior with no customers |
| unlock_{kind}_{index} | Open station/table/area | Cash/progression path, normal vs premium, order, ownership |
| tier_{kind}_{index} | Upgrade station/staff tier | Real gain, current tier, cap, no double apply |
| vault_free_{stat} | RV stat upgrade | Levels granted, max level, conditions, limits |
| vault_bonus2_{stat} | Bonus after upgrade | Extra value, near-max cases; not a separate opportunity if same need |
| vault_upgrade_all | Upgrade several stats | Valid list, total reward, ads count if decided, per-view progress |
| rv_bankruptcy_cash | Help when truly stuck | Real condition, rescue amount, no fake stuck state, playable without RV |
| offer_cash / offer_turbo | Demand-based offer | Scheduler, conditions, expiry; a handler alone does not prove it appears |
| purchase_refund | After a cash purchase/expansion | Optional RV refunds part of the price (preset: 50%), once per purchase |
| unlock_interstitial | After a cash purchase/expansion | Interstitial at a safe moment after the purchase (preset: Sushi `unlock_ad_break`); skipped if the player takes the `purchase_refund` RV |
| menu_home_bonus | Settings/menu → Home or leave, if present | RV in the leave dialog: instant cash or a timed boost for the next session. Interstitial on tapping Home/leave |

Historical idea source: Sushi Bar Boss (no reference HTML; IDs are ideas, not running flows). Numbers like $5K/$10K/$20K, free 20 s, rewarded 60 s, tier ×1.5/×2 are not defaults.

- Make payoff visible: staff truly faster, cash from the right source, tiers with real effect, readable UI; no fake cosmetic boosts.
- In-world zones: separate visible pad, Ads + reward shown, one trigger per entry, off the mandatory route. Converted ground boosters follow [their own rules](ads.md#ground-boosters--ads-boosters).
- Do not attach ads to every sale/purchase if it breaks a fast loop; pick demand points or natural breaks.
- Multi-view packages: describe per-view reward, progress kept, and mid-way cancel; never force re-watching completed views.
- Add offline income, VIP, daily or prestige only when chosen and the base feature is clearly specified.

## Helpers unlocked by Ads

Applies only to tycoons where the player walks a main character (walk-around tycoons, the Walk-around Tycoon preset included). Tap-only tycoons keep their original helper logic. Not for Android IAP-only or no-ads games.

- **Tutorial:** do not touch it. During the tutorial helpers come with stations as in the original game and no helper pads appear; the rules start once the tutorial ends. A game with no clear tutorial applies them from the start.

- **When:** unlocking or upgrading a station also gives a helper (a worker who fetches/carries goods for it).
- **Change:** the unlock/upgrade no longer gives the helper. Price and every other effect (speed, capacity…) keep the game's original logic.
- **Helper pad:** a square floor pad with an Ads label and a helper icon, right next to the station and off the main walkway. It appears as soon as the station is built/unlocked. Walking onto it starts the RV immediately, no confirm step.
- **Ads-only:** no cash option. A helper must never be required to clear a level or open the next area; if the original game requires one, report it to GD as a design bug.
- **Reward:** one completed RV = one permanent helper for that station, saved.
- **Several helpers per station:** once a helper is unlocked, the pad for the next helper appears at the same spot, until the station has as many helpers as the original game gives it.
- **Cancel / no fill / error:** no helper, the pad stays; the player must leave and re-enter to try again.
- **Crew hired in an upgrade panel** (not bundled with a station): keep it as a button, but Ads-only — remove the cash price.
- **Run modes:** Interactive: put it in the proposal table as the recommended option for the user to decide in Step 5. Auto: apply it in the plan as a decided row.
