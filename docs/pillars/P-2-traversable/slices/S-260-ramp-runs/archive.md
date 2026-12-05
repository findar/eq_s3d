# Archive — S-260 Ramp runs

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Ramp runs is step 260** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Every grade cap reads one helper, `layout.slope_run`** (task 1): a Z or U route's jog less a width, a straight route's leg less the two door insets (`routing.DOOR_INSET`: plane to plane), an L's longest leg less its door's inset and its bend square's half width. `_elevation_run` (heightfield zones keep their whole-leg caps), `edits._ramp_run` and `resize._carry_run` call it. Owns widened in `generators/edits.py`: `_join_fits`'s L branch (was longest leg less a width) takes the helper too. Dungeon, cave and warren graph (5 and 20 rooms) and bridge graph seeds 1-10: 22 corridors over 0.5 (to 0.605) to none, but a straightened Bridge (task 2).

## Follow-ups
