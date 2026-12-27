# 5 — The picked shape

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-502-Req-3](../requirements.md#s-502-req-3): a doorway cut bare in rock has no square corner under its roof, and a long level rock passage is no square tube. Both top corners are cut off, the shape the owner picked ([task 2](02-pick.md)): each loses 3 to 5 u by 3 to 5 u in a passage 15 u high, and more in a higher one, each its own size. A level roof edge of 1.6 passage heights or more is cut along its whole length. The floor, the walls and the width at a body's height stay as they are.

## Done when
- [x] `generators/mesh/passage/corners.py` (new) does it, called once in [`route.add_corridor`](../../../../../../generators/mesh/passage/route.py) after the door ends are trimmed, for a passage whose wall is a dark copy ([task 4](04-dark-inside.md)): that leaves laid passages and the classic layout square. The tried code is one dense file that holds all five shapes: its rules stay, but it is written again as small named functions with the picked shape alone.
- [x] `tests/test_passage_corners.py` (new) passes: both corners of every bare rock doorway are cut; the way through keeps its width at 0.4 and 0.6 of its height, and its height over the middle; the judged warren's level run-up (seed 1718275279, `corr_2`: 118 u long, 72 u once step 496's task 3 has laid the warren anew) is cut along both roof edges; the ends and stretches listed below are left; no piece shows its picture at under 0.6 or over 1.6 times its size; a corner follows a winding roof's folds (two caves, each with a slit when cut straight across); a corner with no roof edge behind it is left.
- [x] What stays square, each with its test in that file: a passage with laid walls and the classic layout; both ends of a passage behind a hidden panel (`test_a_passage_behind_a_panel_keeps_its_doorways`, from the tried code); an end that a breach breaks; an end in a room whose walls are laid, or within 6 u x scale of a frame that stands there.
- [x] How a long cut ends, each case with its test: at a cut doorway it runs into the doorway's own cut. Before any other end (a junction's square, a bend, a seam, a bridge's leg) it runs out to a point on the roof's edge, 1 u x scale short of it. It stops 4 u x scale short of a frame or a breach that stands across the passage, and as far short of a door whose room has a painted stone frame (`mb.ctx.reveals`): [`_wrap_reveals`](../../../../../../generators/mesh/passage/reveal.py) turns only sides and soffits to stone there, and a slanting piece would stay rock inside the stone.
- [x] `test_a_corridor_wall_and_ceiling_end_at_the_wall_plane` in [`tests/test_floor_joins.py`](../../../../../../tests/test_floor_joins.py) keeps its ten seeds; its two last assertions become one: on a jamb, or on the door's top.
- [x] `_look_459_3` in [`tests/test_hall_length.py`](../../../../../../tests/test_hall_length.py) gives each gallery its plain rock (`plain_rock`) before it builds it, so its corners stay square there. `test_a_gallerys_wall_has_no_long_flat_piece` reads the walls from the faces; without this it takes the corner pieces for walls and fails (91 and 105 u today, where 12 is allowed).
- [x] The module is named in `scripts/parts.toml` and [`scripts/check_passage.py`](../../../../../../scripts/check_passage.py), and both checks pass.
- [x] 46 random dungeons before and after, under the lock: the walk passes in each, no gap, no place that sees out and no crack more, and at most 1.5% more triangles in all (0.8% over 47 when it was tried).
- [x] The corpus: the same 25 cases as [task 4](04-dark-inside.md) and no other. The room recordings (`python scripts/record_rooms.py --check`): at most these 11, each only in its walls: `cave_graph`, `corrupted_sanctum_sarnak`, `ice_keep_dragon_hewn`, `lava_forge_giant_built`, `mine_delve_ogre_rough`, `outdoor_cave`, `outdoor_tomb_goblin`, `sunken_ruin_lizardman`, `temple_human_hewn`, `tomb_froglok`, `warren_kobold_rough`. Of the pinned hashes only `rough` and `hewn` in `test_walls_mixed` move. All recorded again in one `Behaviour:` commit. `tests/test_material_names.py` passes unedited: if it doesn't, the classic layout was cut.
- [x] The nine marked places are drawn again and looked at, and with them one long rock passage that has frames along it ([step 497 task 20](../../S-497-picked-shapes/tasks.md)): a frame's head is filled from wall to wall up to the roof, so a cut may run into it.
- [x] These pass whole, slow cases included, under the lock: `test_closed`, `test_winding_mesh`, `test_wind_route_mesh`, `test_rough_corridors` (stairs and bridges keep a roughness of 0), `test_drops`, `test_door_width_ceiling`, and the files [task 4](04-dark-inside.md) lists. Then the quick tier under the lock.

## Pitfalls
- Read the corner's points from the faces just laid. Where no face of the passage stands at the corner, cut nothing. No dungeon in 93 has such a corner today, so a unit test proves this, not a seed.
- Cut a long edge only where it is level and a facing edge stands one passage width away. Cuts along a flight of steps could be seen through.
- Lay each short piece's picture in the piece's own plane. Laid by its length, 18 of them showed it up to ten times stretched.
- Sizes grow with the passage's height over 15: a giant's passage is 55 u high, a froglok's 12.5, where a height of 9 u over the floor is already in the cut. So a test's heights are shares of the passage's height.
- A mouth can be splayed wider than its doorway: a test looks for the corner's face in the wall's plane, not at the doorway's edge.
- Leave the doorway a breach breaks: corner pieces there turned into about a hundred extra faces.
- The frame case's seed in the tried tests is out of date: step 500 moved which doors have frames. Take the first seed from it that has one.
- With props on, a torch beside a doorway may slide 3 or 4 u: `room_context` reads walls and roofs by their slope, and a corner piece is neither. That is expected.
- Call it only from `add_corridor`: `well_gaps` builds a trial stair without a passage.

## Result

✔ e4454166, 6bba90a8, fabe2f54, 41671dbf, 7f087321 · quick `6960 passed, 7 xfailed, 10 warnings in 876.50s (0:14:36)`, nothing mended after it; gate and full: lead batch. 46 dungeons +0.54% triangles; a cut runs into the upper corners of the frames along a passage.
