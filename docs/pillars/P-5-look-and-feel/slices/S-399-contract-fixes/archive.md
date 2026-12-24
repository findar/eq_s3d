# Archive — S-399 Contract fixes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Fix the non-slot breaches: Lip, narrow, fill and sliver held at their roots in the Outline; Door steps run in rounds, a flat-ended finger counts as sharp; A wall Prop never overhangs a shallow bend | `48c8d2d0`, `45c522b4`, `f820fc84` |
| 2 | Acceptance section: Acceptance for the contract fixes, seed 2002 | `baf33601` |
| 3 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Contract fixes is step 399**. Opened from open items whose files no step in flight owns.
2. **A door's floor is 4/3 of the door wide** (`DOOR_CLEAR_SHARE = MIN_WIDTH_H / 3`, the contract's 3 H + 1 H over the corridor's 3 H): Cells reaching into a door's way join whole, and the wander's points there go back (`_door_ways_back`). Pinned by `test_outline.py::test_a_doors_floor_is_the_contracts_narrow`.
3. **A corner cut by a door is 45 degrees on its shorter leg** for grid and facet alike (`_door_legs`); `FACET_DOOR_RUN = DOOR_REACH - LIP_RUN` (18.5 u).
4. **`_door_steps` reads the wall as built** (split long edges, both directions, as the contract's `_lip_run`), in up to 4 rounds.
5. **The wander keeps `max(fill - WANDER_TAKE, FILL_FLOOR)` of the Box** for rough and built walls (not hewn).
6. **Task 1's Owns widened to `generators/decor/placement.py` and its tests** (the lead, 2026-12-10), for the shallow-bend fix: `into_a_wall` also stops a wall Prop reaching more than `BEND_DEPTH` (`WALL_MOVE - WALL_FLUSH`, 0.95 u, along its own normal) behind a wall bent under 60° from its face, which the build's `_on_wall` would drop (district_decor seed 3 room_1: a 5.84 u torch over a 37° bend, built and staged Props differed).

## Follow-ups

- **slot_pair at thorough seed 7919** (blob/voronoi, h=5, w_h=25, door N, one slot, pair=True): the lower room's slot 0.1% off its floor. Breaches on master too; a slot family for this step's slot tasks.
- **narrow "2 pieces" with every door met** (explore sweep seed0 50000, draw 440: cross voronoi, h=6): a lobe joined by a ~22 u neck, under the 4 H disc. Not door-related, so the door repair doesn't see it. Breaches on master too. Fix needs a choice: add Cells to widen the neck, or drop the lobe.
- **sliver beside a wander wall spike** (same sweep, draw 633: long voronoi, h=21): the wander lifts one Box-side point 7.4 u while its neighbours move ~2 u, standing a thin wall spike that leaves a 1.9 u2 floor finger; `_blunt_spikes` and `_shave_fingers` both give up on it. Breaches on master too. Likely root: the wander should not stand a lone-point spike (a `_pinches`-style check).
