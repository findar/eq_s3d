# Archive — S-71 Stair records

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Connector records name a stair's shape (`straight`, `switchback`, `spiral`, `water_column`), flights and landings; the map's Stairs layer labels each; 626 stairs over 160 layouts, 0 mismatches | `0538cedc` |

## Decisions

1. **Stair records is step 71** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A connector's shape is what the builder builds** (task 1). `builder.stair_shape` reads `geometry.stair_layout`: a `water_column` only where `CorridorSpec.shaft` is set and `shafts.shaft_fits` holds (0 risers, flights and landings: it is swum), else `spiral`, `switchback` or `straight` (a cramped stair is one flight). Landings are `flights - 1`; `switchback` stays, True for a Switchback only. The map labels stairs on a new "Stairs" layer.

## Follow-ups

- The map's "Stairs" layer has no legend row, and its labels are not looked at in the browser viewer (task 1).
- The in-client EQ map files (`eqmap`) carry no stair labels (task 1).
