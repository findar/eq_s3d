# Archive — S-63 Page fixes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Panel state and tooltips: Script-set Controls values show at once; tooltips; rule set readout | `c32e525f` |
| 2 | Acceptance section: Step 63 page fixes | `c31b88b6` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Page fixes is step 63**. Opened from open items whose files no step in flight owns.
2. **A script's write reaches the panel through wrapped setters** (task 1): `panel.ts` `watchControlWrites` wraps the value setters of inputs, selects and options once per prototype and runs `syncControls` for a write inside the panel; a MutationObserver takes only attribute and option-list changes, never the panel's own readout writes.

## Follow-ups

- **WASD acts while a header button has focus** (task 1): only form fields hold the movement keys, so with Generate, Map or Reset View focused (after a click, before the view is clicked) W flies the view and Space both presses the button and flies up. Stopping them in the header the way `main.ts` does for the Files list would fix it, at the cost of a click on the view before flying after Generate.
- **`web/src/api.ts` types lag the server** (task 1): `ZonePlan` lacks `layout`, `rule_set`, `walls`, `features` and the scale fields, and the sidecar's `layout` report lacks `rule_set`; [`web/src/panel.ts`](../../../../../web/src/panel.ts) widens them locally. api.ts belongs to step 67.
- **The full page hangs in the hidden Browser pane** (task 1): on master too, the page served on its own port stops before `/api/zone_types`, so the page as a whole was not looked at; the panel code was checked on a harness page holding the real panel markup.
