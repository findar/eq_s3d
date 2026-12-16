# Archive — S-432 Deep climax, descent, branching

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Deep climax, descent, branching is step 432**. Opened on the user's pick of step 390's proposals.

2. **Step 432 re-planned after its first try** (the lead, 2026-12-12). The worker built tasks 1 to 3 but stopped: moving the climax (deepest share 0.00-0.53 to 0.68-0.99 per layout) moves room types in nearly every graph zone and broke 59 seed-pinned quick tests, task 2's weights would do the same, Job B undoes the climax in cave, classic and Districts, and `branching` on graph needs its own rule set. Patches and measures: `F:\Dev Projects\eq_s3d-scratch\s432\`. Tasks 1, 2 and 7 (one re-pin pass) land together after step 430's junctions merge, so layouts move once; task 8 keeps the climax through Job B; task 3 follows.

3. **Task 1's test is the engine's climax** (task 1, `7be090b9`). `deep_to_far_end` makes the engine's climax the deepest room in every zone (`tests/test_deep_climax.py`, seeds 1-40, 16 and 30 rooms, six rule sets and races, 40/40). On the built spec Job B's rewiring after pacing still leaves graph 0.69-0.99 per layout, classic 0.82-0.85 and Districts 0.76-0.96 per District (seeds 1-160); the built-spec 0.9 bar is task 8's.

4. **classic_eq's main path is descent-led at 0.12** (task 2, `cbc96c3b`). The first weights (`c57ce7e7`: stair_hall and undercroft at 0.2, side rooms 0.35) broke the rule set's own G6 large-room band and a temple's nave (stair_hall and undercroft leave a second Area); 0.12 with descent 6 passes both and gives Level changes on the route fortress 1.41/1.90, temple 1.45/2.27 (16/30 rooms; master 1.24/1.26, 1.14/1.31). Classic's Level per depth band doesn't fit: the classic layout has no Levels.

5. **Task 7 restarts on `cbc96c3b`** (2026-12-15). Its first pass re-pinned 14 files against `c57ce7e7`'s recipe; the recipe fix moved those layouts again (122 quick failures on `cbc96c3b`), so they were taken out and kept as `F:\Dev Projects\eq_s3d-scratch\s432\task7_repins_against_c57ce7e7.patch` (its scans and predicates in `s432
esize`, `intr`, `floors` and `scan_*.py` are reusable). Landed: the step-6 goldens and the framed cave seeds (`41b71f5e`). Left: the 122 quick failures in `s432\quick5.log` (with `test_corridor_clearance`, `test_district_decor`, `test_edit_tint`, `test_edits_topology`, `test_eqmap`, `test_floor_cuts`, `test_floor_joins`, `test_gate_props`, `test_hidden_walls`, `test_junctions`, `test_outdoor_dungeon_host`, `test_room_layouts`, `test_rough_corridors`, `test_survey_sky`, `test_walls_mixed` and `test_water_below_doors` seen failing on the earlier recipe too) and the slow files.

6. **Task 9's three walk faults were Outline and placer bugs** (task 9, `f5b75000`; Owns widened to `generators/room_layouts.py`, the dais placer). goblin 67: `_close_holes` collapsed a pinhole onto a vertex that folded a Cell's fan, and a slime pool cut across it left an open seam (`_pinhole_target` now takes a sound target). gnoll 44: two link Throats' sides 0.0104 u apart left hairline Cells (`_snap_to_doors` snaps a side onto an earlier Throat's). temple 34: a dais took a slot link Throat whole and its fanned top held no face there (`RoomGrid.keeps_throats`). Walk 720/720 on seeds 21-80; the room corpus is unchanged.

7. **Task 10's moved ceiling was a junction the Affected_Set missed** (task 10; Owns widened to `generators/resize.py`, the resize path's `_affected`). Narrowing graph16 seed 2's room_2 moves corr_14 6 u south, and the S-430 junction where corr_3 crosses it moves with it; corr_3's legs stop at the square's edges, so its floor, walls and ceiling dip move. A crossing must move both passages, so the fix is not in the ceiling: a corridor whose junctions changed is now in the Affected_Set. graph16_s2's refused-resize list was stale since step 432's layouts (the same with and without the fix): room_5 and room_14 refuse to lower, room_15 no longer.

8. **Dramatic doubles only the vertical rules that open a Level** (task 7, `3fc776e7`; Owns widened to `generators/layout_engine.py`'s `scale_vertical`). After task 2, V7's dramatic counted fewer Levels than moderate (classic_eq 2.5 against 2.6). Doubled galleries and bridge halls (a dead-end room over a hall, never a tenth of the floor on its Level) filled the one Area's four links before a stair_hall (which needs it at two) could open a wing below. `scale_vertical` now scales, at factors other than 0 and 1, only rules whose above/below edge reaches an Area (`opens_level`); moderate and flat builds are unchanged. V7 levels moderate/dramatic: classic_eq 2.600/2.700, warren 2.400/2.425, temple 2.600/2.800 (seeds 0-31: margins +0.21, +0.16, +0.21).

9. **A path is judged against what is built** (task 7; Owns widened to `tests/test_wind_route.py`). `test_stored_paths_clear_everything` failed on cave 22 dramatic seed 8 (since `3fc776e7`) and cave 20 flat seed 3 (before it): corr_19's and corr_2's lines, set by `entry_paths` as the layout's `_entry_clear` angled them, crossed the route boxes of corr_18 and corr_1. Both of those have a path, and the mesh builds a corridor with a path as that one strip, with no legs or bend squares (`MeshBuilder.add_corridor`); the lines keep 3.0 u and 58 u from those strips. So the test now checks another corridor's path strip when it has one, else its boxes, and `entry_paths` is unchanged (rejecting such a line would leave an angled corridor's doors with no line). The "corr_2 under `-n auto`" was the 20-flat case, not the same build: cave 22 dramatic seed 8 is the same spec alone, after each other sweep build in one process, and under six hash seeds.

10. **A pit ramp's lip runs its texture on** (task 7, `1890155e`; Owns widened to `generators/geometry.py`'s `_add_pit_ramp` and `_pit_poly`). wall_texel seed 30 (step 432's layouts) laid a lipped pit ramp whose lip sections, each leaning a little off the last, broke their projected texture at every joint (0.134 of a repeat). A lip face now takes up the `u` the last section left at their shared foot. The fault is in master's code (step 435), so the fix belongs on master too. Also re-pinned for step 432: four `test_decor_builds` cases (`fffdf045`) and tomb_froglok's recording, 105 to 112, the first seed with a framed corridor past its band holding every type and wall style 105 did (`9c2cdc44`).

## Follow-ups

- Classic's Level per depth band (S-432-Req-2): the classic layout has no Levels (1 per zone, no Level change on any route), so it needs the classic engine to stack (task 2).
