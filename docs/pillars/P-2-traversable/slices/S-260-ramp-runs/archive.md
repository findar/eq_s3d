# Archive — S-260 Ramp runs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `layout.slope_run`: one run measure behind the layout, edit and resize grade caps, plane to plane as step 256 builds; corridors over 0.5 22 (to 0.605) to 0; `_straight_cor` refuses a straight route that can't carry its rise | `fed83dba`, `e79ba734` |
| 2 | A Bridge's leg is flat to the wall plane and slopes between the planes: 45 decks 0.000 u off the room's floor at the door (was up to 1.01 u), every deck grade at most 0.5 | `ea1e4b90` |

## Decisions

1. **Ramp runs is step 260** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Every grade cap reads one helper, `layout.slope_run`** (task 1): a Z or U route's jog less a width, a straight route's leg less the two door insets (`routing.DOOR_INSET`: plane to plane), an L's longest leg less its door's inset and its bend square's half width. `_elevation_run` (heightfield zones keep their whole-leg caps), `edits._ramp_run` and `resize._carry_run` call it. Owns widened in `generators/edits.py`: `_join_fits`'s L branch (was longest leg less a width) takes the helper too; and `tests/test_outdoor_dungeon_host.py`: dragon 30 seed 3's floors moved, its plan's cliff opening (152 u) now within the bar, so the test's kind for it reads cliff opening. Dungeon, cave and warren graph (5 and 20 rooms) and bridge graph seeds 1-10: 22 corridors over 0.5 (to 0.605) to none, but a straightened Bridge (task 2).
3. **A Bridge's leg is flat from a door point to its wall plane and slopes between the planes** (task 2): `BridgeLayout.slope` / `leg_z` / `share`; `_add_bridge_leg` builds its plain pieces on it, and the door floor readers (`geometry._corridor_openings`, `sqlexport.corridor_openings`) take the end's own floor for a Bridge too, `transitions._legs` the deck's share. `LayoutGenerator._straight_cor` refuses a straight route whose `slope_run` can't carry the rise (the U-route's cap didn't bind it: warren graph dramatic 20 seed 8 corr_19, 11.6 u over 19 u, now no Bridge). Owns widened: `_corridor_openings`'s one condition (the lead named it another worker's; a one-line merge), `generators/sqlexport.py`, `generators/transitions.py`, `layout._straight_cor`. Bridge sweep and cave/warren graph 20 seeds 1-10: deck at the doorway 0 u off (was up to 1.01), grades at most 0.5.

## Follow-ups

- **A route line's strip steepens on the inside of its bends** (cave graph seed 3 corr_2: centre-line grade 0.445, the inner edge's faces 0.53): the angled line's cap (`_set_entries`) reads the centre line. Not from step 260; the winding legs' inner edges are steeper for the same reason.
