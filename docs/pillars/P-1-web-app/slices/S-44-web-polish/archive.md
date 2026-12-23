# Archive — S-44 Web polish

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Tooltip, script values, keys in sliders: The Controls panel reads its controls, so script values show as sent | `615cc9b8` |
| 2 | Acceptance section: Step 44, web polish | `d3290ae5` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Web polish is step 44**. Opened from open items whose files no step in flight owns.

2. **The panel is derived from the controls** (task 1): one `syncControls()` in `web/src/main.ts` sets which fields show and the slider readouts from the controls themselves, on any input or change in the panel and again at Generate. Keep no copy of a control's value apart from its element.

## Follow-ups

- A value set by script with no event shows on the panel at the next Generate, not at once: the page has no signal for it (the rest of [P-1-6](../../OPEN.md#p-1-6)).
