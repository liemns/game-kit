# Cash/Ads upgrade button

Applies to upgrades priced in in-game currency within an approved Ads-only/Hybrid design. No Ads for IAP-only or no-ads games. One button per stat that switches content and behavior by affordability; never two side-by-side cash/Ads buttons for the same offer.

## Display and behavior

| Condition | Button content | Behavior |
| --- | --- | --- |
| Below cap, cash ≥ next price | Cash icon + price | Deduct exactly the price, grant the normal purchase levels |
| Below cap, cash < next price | Video icon + Ads · +N Levels | Grant the shown levels only after a completed RV; no cash deducted |
| At cap | MAX, disabled | No charge, no ad |
| Short on cash and RV not ready/no fill | Keep Ads label in unavailable state | Never look free, no grant; keep normal earn/upgrade path |

- Exactly the price counts as affordable. Refresh immediately after earning/spending, level up, price change, save load or reaching cap. Never show a stale price or keep showing Ads once affordable.
- Fix N per upgrade type and whether it is permanent or per run. Do not default +5 for every stat; starting units/weapons may need other values. Do not turn a run-start bonus into a permanent unlock.
- With fewer than N levels to cap, show the real levels granted before watching; never advertise +N and grant less.
- Lock the offer at tap time: the cash path re-checks balance/price before deducting; the Ads path keeps the advertised reward for the whole request. Cash changing during the ad never switches it to a cash charge.
- Lock repeat taps while processing. A valid completion grants once and updates UI/save per the decided scope. Cancel, error or no-fill keeps cash, level and progress; no bonus.
- Show the upgrade result with fitting stats/models. Never raise prices or cut free income to push the button into Ads.

Walk-around Tycoon preset variant: the price button shows a green "▶ AD" badge when cash is short; tapping it runs RV for that exact level (see [preset](presets/walk-around-tycoon.md)). Crew hires/levels are not cash/Ads buttons there: they are Ads-only (`crew-<key>`).

## Data to fix before implementation

Per stat: normal price, levels per normal purchase, N levels per RV, cap, save/reset scope and RV limits if any. In Interactive mode, ask and wait for approval of open values before editing source. Follow [ads rules](ads.md) for pause, no-fill and completion; do not add unapproved caps/cooldowns.
