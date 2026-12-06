# Archive — S-304 Dug straight ramp

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Dug straight ramp is step 304** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A climb that folds no way is dug straight** (task 1): "fits one flight" read as the leg's
   straight plan (one flight, or flights in a line with landings): a ramp level to each door's wall
   plane, sloped at most `DUG_RAMP_GRADE` 0.5 (a corridor's ramp cap) between, else the built flight.
3. **The dug ramp rides the pit flag** (`StairLayout.pit` with `dug_ramp`, no knots), so `geometry.py`
   alone changes: the sidecar and maps name it `pit` / "pit ramp", and the layout's dug-route preference
   now takes the first clear straight route (raced 2, 5 and 2009 swapped a pit for a straight ramp).

## Follow-ups

- The map and sidecar name a dug straight ramp "pit ramp" (`builder.stair_shape`, `eqmap`, `mapview`);
  a label of its own would need those files.
- A dug straight ramp is a plain ramp in the corridor's surfaces: no rough walls (a rough leg's
  falling ceiling would fail a stair's full-height headroom check).
- No dug straight ramp seen in 3D yet; goblin and kobold dungeons at moderate 12 held no straight dug
  climb over seeds 1-10 and 2001-2010 (raced graph moderate 12 seeds 2, 5, 7 and 2009 have one each).
