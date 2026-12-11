# Archive — S-385 Blob notches

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A voronoi room's corner Cell a door's floor reaches is cut at 45 degrees, held `FACET_CLEAR` off it, its corners pinned against the wander: plain Boxes 2 to 0, strips 0, lips by a door 188 to 116; goldens and five room recordings re-recorded | `0c5c63f8`, `92da69bf`, `baf68a76` |
| 2 | Acceptance section | `baf68a76`, `a0b24d53` |
| 3 | The user's look passed, 2026-12-09: "yes it keep it's rough shape" | — |

## Decisions

1. **Blob notches is step 385** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A voronoi room's corner Cell a door's floor reaches is cut at 45 degrees, stopped short of that floor** (task 1): `_voronoi_corners` takes the Core, Throats and collars, as `_grid_cells` and `_facet_cells` do; the triangle sits on the shorter of the Cell's legs along the Box's sides, its slant moved toward the corner until it stands `FACET_CLEAR` off them all (`_corner_reach`), the Cell whole where the leg falls under `LINK_MIN`. A Cell none of them reaches is as drawn. The cut's three corners are pinned for the wander alone (`SNAP` squares added to its keep-still rects): unpinned, a leg's end on the Box's side wandered in and made a lip past the collar. Over step 355's sweep: plain Boxes 2 to 0, strips 0, lips by a door 188 to 116 (84 lose one, 12 gain one, in rooms whose draws moved; a draw-shift control gains 22, loses 25). Nothing in geometry.py changed.
3. **Re-pins from the moved draws** (task 1): `test_a_wander_never_closes_a_way_growth_left_open` seed 275 to 277 (its docstring's re-pin rule); `test_lava_set` `ISLAND_AT` lava_forge 0 room_10 (voronoi; its corner cut left it no island) to 22 room_7, the first seed with one. Goldens classic_eq, warren, ogre, walls_mixed rough, and five room recordings re-recorded (warren_kobold_rough, mine_delve_ogre_rough, outdoor_cave, outdoor_tomb_goblin, cave_graph) (only voronoi rooms move; corridors same).
4. **Owns widened to two decor test files** (task 1): the re-recorded warren_kobold_rough room_5 put a 2 u mushroom whose origin cell's middle lies 0.009 u past its plan, 0.88 u lower; `test_floor_and_raised_props_stand_on_their_bottom` always added the origin's cell, while placement adds it only when no middle lies in the plan (`poly_cells`). Its bottom check now reads the cells as placement does (`_footprint(..., origin=False)`); the other `_footprint` checks keep the origin's cell. And `test_a_dais_over_the_middle_still_has_its_doors_checked_wide` re-pinned seed 0 room_16 to room_13 (its own re-pin rule). Step 384 owns decor; neither touches its changes.

## Follow-ups

- A voronoi room's wander still makes lips beside doors elsewhere (116 of 1066 doors in step 355's sweep): a wall vertex on the Box's side just past a collar wanders in. Pinning such vertices as the corner cuts' are would likely clear most; it moves every voronoi room.
- Not seen in 3D by the worker: raced 2010 room_5 and graph 39 room_2 are measured and drawn in plan only.

