# Archive — S-47 Zone row

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Zone row is step 47** (the user, 2026-11-30: "Continue working on open items, as parallel as possible"). Opened from open items whose files no step in flight owns.
2. **Stock's indoor/outdoor flag is `time_type`, not `ztype`** (task 1, `ef73d09`). PEQ keeps `ztype` at 255 (EQEmu: "usually FF"); `time_type` carries umbrella decision 19's list (0 indoor dungeon, 1 outdoor, 2 outdoor city, 3 dungeon city, 5 outdoor dungeon). The export writes both, plus sky, clips, density and all five fog sets, from `styles/zone_row.json`.

## Follow-ups

- [S-17 acceptance](../../../../acceptance/S-17-export.md) X.2 still says the zone row keeps its fog, clip planes and sky and that `UPDATE zone` sets only the safe point and `underworld`; since task 2 it also sets the zone type's row values.
