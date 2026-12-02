# Archive — S-91 Gate residuals

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The four named seeds pass on master (P-2-16 by `81b1730a`, P-2-7 by `c31edefc`, ice_keep by `d745e9dc`, sunken_ruin rerolled by `8b3dd115`); seeds 1-40 of the four settings 160/160 after a pinhole fix that keeps a Throat's corner out of the Throat | `e398c5ec` |
| 2 | The drop corridor's 4 u seam gap is retired: the seam wall test keeps a drop's low legs apart; 160/160 intrusion builds before and after | `6aa0b0c0` |

## Decisions

1. **Gate residuals is step 91** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The named seeds all pass on master `139e25df`** (task 1). [P-2-16](../../OPEN.md#p-2-16) seed 1020: fixed by
   `81b1730a` (step 39 task 1, the slit fill; same rooms failing and passing). [P-2-7](../../OPEN.md#p-2-7) seed 26:
   fixed by `c31edefc` (step 22 task 5, a pinhole collapses onto the Throat's corner; same layout).
   [P-2-6](../../OPEN.md#p-2-6) s1985365888 (fails at Decor normal only): fixed in the step 39 merge `d745e9dc` (same
   layout). P-2-6 s313486578: passes since `8b3dd115` (step 38 task 2), which redrew the corridor graph, so a reroll;
   its old layout redressed on master still fails, from a gate reading (Follow-ups).
3. **Task 1 widened to `generators/outline.py`** (the cause of a new seed in the named settings): seeds 1-40 over the
   four settings gave 159/160 on master; cave_first:sunken_ruin graph moderate 24 seed 11 failed "room_2: wall across
   throat". A welded sliver's pinhole collapsed onto a vertex 0.58 u inside the Throat and pulled the outer wall in.
   `_close_holes` now retargets such a pinhole (one sharing a vertex with the outer wall, its target inside the Core
   or a Throat) onto the vertex on the most Core/Throat sides; a pinhole inside the floor collapses as before, so
   every golden keeps its bytes. 160/160 after (also merged with step 95's outline, `cb4d1443`, which doesn't cover
   this case).
4. **The drop seam gap is gone** (task 2): `_drop_seams_clear`, `DROP_STEP` and `DROP_SEAM_GAP` removed (Owns
   widened to the call in `_drop_fit` and the constants, which only it read). Intrusion builds, classic and graph,
   16 and 24 rooms, moderate, seeds 1-40: 160/160 pass before and after, 74/74 with drops (86 drops); one build
   (classic 24 seed 28) now takes a drop the gap refused, and passes.

## Follow-ups

- `check_features`' walled-off reading (`analyzer/traverse.py`) labels its 2 u free-cell grid 4-connected, so a
  diagonal neck a body passes reads as walled off. P-2-6's s313486578 layout from `151f63a1`, redressed with master's
  walls and Features, fails "room_10: floor walled off at (665.1, 11.1)" though the neck to that pocket is 6.1 u wide
  (`PASS_MIN` 6, a body 4); labelled 8-connected it joins. Not reached by any build of seeds 1-40 here.
