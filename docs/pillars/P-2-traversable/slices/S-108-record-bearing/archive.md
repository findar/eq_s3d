# Archive — S-108 Record bearing

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A cave's layout record says `"bearing": true` when its doors sit on the bearing line, and the grade cap's oracle reads it; 0 of 16557 corridors' answers differ over 2880 plans | `c950b642` |

## Decisions

1. **Record bearing is step 108** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The record says `bearing`** (task 1, `c950b64`): `LayoutGenerator._layout_record` writes `"bearing": true` (only when true, beside `jitter`) when the engine placed a cave's doors on the bearing line; `run_for` reads it. A bearing build's `.zone.json` `layout` gains the key; no other build's record moves, and no golden moved (2880 plans, 0 runs differ).

## Follow-ups
