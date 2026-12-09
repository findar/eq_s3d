# Archive — S-67 Map names

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | District labels and plain names proven over districted seeds 1-40 (landed in steps 45 and 48) | `1b4596b2` |
| 2 | No two District regions overlap (`mapgeom._split_shared`) | `44b63554` |
| 3 | Acceptance: [step 67](../../../../acceptance/S-67-map-names.md) | `34c80440` |

## Decisions

1. **Map names is step 67** (the user, 2026-11-30: "Keep on going maximum speed ahead"). Opened from open items whose files no step in flight owns.

2. **Labels, names and failed traces were already done** (task 1, checked against the code): steps 45 and 48 landed
   them and their slices aren't closed, so P-4-3, P-4-6, P-1-21 and P-1-23 still read open. This step adds the seeds
   1-40 sweeps that prove them; no code change for them.
3. **No two District regions overlap** (task 2): `mapgeom._split_shared` gives a cell two regions claim to the
   District whose own room is there, else to the first to reach it growing a cell at a time, a tie to the lower id.

## Follow-ups

- Rooms of two Districts stacked on different Levels: the shared spot goes to the lower District id, so the other
  District's region has a gap there; the upper room (what a top-down map shows) would be the better owner, but
  `DistrictPiece` carries no heights.
- From the look (67.2): the Map's key lies over rooms ([P-4-18](../../OPEN.md#p-4-18)) and, as the District areas are colour coded, their names could sit in the key only ([P-4-19](../../OPEN.md#p-4-19)); both are step 375.
