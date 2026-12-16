# Archive — S-433 Shapes that read

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Bone, T and clover say what they must measure as built (`reads`), are drawn only where their doors fit them (`shape_fits`), and their floor is their parts in every finish; seeds 1-160: 176 drawn, 176 read (before 1455, 1 read) | 5d54f594, 7b512ed5, 5f936ed1, e6830988 |
| 2 | `docs/acceptance/S-433-shapes-that-read.md` (433.1-433.10) and its README row | ed500a19 |

## Decisions

1. **Shapes that read is step 433** (the user's look, 2026-12-12). Opened from the user's look.
2. **Each shape says what it must measure as built** (`reads` in `rules/shapes/templates.toml`, read by `shape_templates.reading` on the floor's grid): a dog bone's waist at most 0.5 of its narrower end (the user's rule); a T's stem at most 0.5 of its bar's length, its bar at most 0.6 of the Box deep; a clover's 3 leaves, each pinch at most 0.55 of the nearer leaf's reach from the middle, each leaf at least 0.5 of its area beyond the circle through its wider pinch. The loader holds every band corner of the parts' polygons to these, covering at least 0.68 of the Box (`READ_FILL`), with each part `min_width_h` on the shape's smallest Box (`min_side_h`: bone 12 by 14 H, T 10 by 15, clover 14 by 14).
3. **A shape that reads is drawn only where it reads** (`outline.shape_fits`, used by `wall_styles.pick_shape`): its Box at least `min_side_h`, and a way to lay it (flips, and a quarter turn for the clover) with at most 0.04 of the doors' Throats, clear ways and slot links off its parts' polygons (`FIT_MISS`), and the parts with the Core and every way and collar on them still reading with a margin (0.9 of each rule, 0.8 of the pinch: `READ_MARGIN`, `READ_MARGINS`). A room where none fits draws another shape by the style's weights. The 402 rooms that didn't read (66 room_3 and room_4, 35 room_1 and room_7, 20 room_9, 7 room_5) now draw a blob, a cross or a rect.
4. **Its floor is its parts in every finish**: the Core shrinks onto the parts' polygons (`_shape_core`); a rough or built room's Cells are cut along the parts and the collars, the pieces off them joined where convex and split by the doors' clear ways, and only pieces on the parts join a Cell's rest; growth stops at the floor and a hair (0.66, `READ_HAIR`), and so does the wander; a hewn room's corner cuts halve, then go, where they would take it under that.
5. **Three drawing fixes found on the way, for every room**: a wandered wall point never turns a Cell's side back on itself (`_folds`: a 4 u spike of floor on a clover's wedge); a grid corner Cell cut along its own diagonal keeps its outer half (`_cut_corner`: a T's bar lost 0.08 of the Box); a part's nub off a Box corner (both legs under 6 u) is given back (`_corners_whole`: a lip by a dog bone's door). `test_outline`'s wander pin moved 277 -> 335 (277's full wander pinches nothing now).
6. **A door step reads the wall as the outline gives it** (`_door_steps`, for every room): back on the Box's sides (`_on_box`), so a point rounded 0.0005 u off a door's plane no longer reads a 3.5002 u lip as 3.4989 u (a dog bone, seed 692, in the contract property). `test_walls_mixed`'s named-style bytes re-recorded.
7. **Owns widened** (all for the drawing the proportions need): `generators/wall_styles.py` (the fit in `pick_shape` and `_draw_rooms`), `tests/test_outline_contract.py` (the new shapes' contract test draws only the Boxes and doors a build draws them in, and checks each reads), `tests/test_outline.py` (the re-pin, and no style-fill check for a laid shape: it takes its parts' floor), `tests/test_walls_mixed.py` (its byte pins), `tests/test_topology_levels.py` (three step-6 goldens: classic_eq's and temple's clovers draw a blob and a cut), `tests/fixtures/rooms/` (seven corpora re-recorded).

## Follow-ups

1. **The new shapes are rarer**: 176 bones, Ts and clovers in seeds 1-160 (nine races, twelve themes) against 1455 before (1 of which read). Most rooms' doors don't lie on a shape's parts; a layout that puts a hub's doors on a clover's leaves or a T's bar ends (stage C's ports) would draw them more often ([P-5-382](../../OPEN.md#p-5-382)).
2. **A hewn and a built clover look alike**: each leaf is its octagon, cut along straight walls ([P-5-383](../../OPEN.md#p-5-383), parked).
