# 20 — Frames along a long passage

Index entry: [`tasks.md`](../tasks.md) task 20. On a branch of its own, beside the branch of tasks 10 and 12.

## Goal
[S-497-Req-12](../requirements.md#s-497-req-12). The owner's pick a ([decision 12](../archive.md#decisions)): a long level passage has frames across it at even steps, of the stone its doors are framed with, and wooden pit props in a mine.

## What there is
A passage is one wall, one floor and one roof from end to end. Judges marked that in 31 pictures of [the look for faults](../../../../../acceptance/RESULTS-2026-12-26-faults.md), 11 of them at once. In 33 fresh dungeons of eleven themes 182 level stretches are 30 u or longer, five or six a dungeon; one in ten is over 119 u.

A draft of all of this was built on 2026-12-26 and tried on 19 dungeons of all twelve themes and seven races: the walk passes, nothing is open, a dungeon has 2 to 4 more triangles in a hundred and takes no longer to build. The worker's brief names the patch: start from it. What it lacks is a test, the numbers in the texture sheet, and the recordings.

## Done when
- [x] **Where they stand** is worked out from the plan alone, by `passage_frames(spec, cor)` in `generators/shapes/passage_frames.py` (new), so the mesh, the decor and the checks read the same places. Each straight, level stretch with a wall on both sides and at least 30 u long has them: stone about every 48 u, timber about every 24 u, their number rounded to the nearest (the draft rounds down) and at least one, the first and the last half a step from the stretch's ends. There is none within 4 u of a room's wall, on a flight, a ramp, a bridge, a ladder, a drop, a pit or a flooded stair (`cor.shaft`), where passages cross, or where two walls meet.
- [x] **What they are made of** is a new field of the passage, `CorridorSpec.frames`: a material's name, written to the JSON only when set. A laid wall takes its own door frame's stone (`materials.door_frame`); an iron wall the black casing, each rivet round; raw rock, clay and ice what the theme's doorways across a passage take there (`transitions.doorway_material`: timber in the mine, the warren and the fortress, blocks cut from the wall in the others); a natural cave nothing.
- [x] **Their shapes** are the sheet's, row a (`frames` and `pit_props` in [`candidates/passages.py`](../candidates/passages.py)). All sizes are a human's and grow with the passage (`corridor_body_h`). A frame takes at most 3 u of a human's 18 and leaves at least 12 u of headroom, and the same share for every race: the gate's own rule for a frame (`traverse.check_transition`) passes at every one for a human, a froglok, an ogre, a giant and a dragon.
- [x] In an uneven tunnel the walls and the roof keep back beside a frame, so both jambs and the head show.
- [x] No Prop and no lamp stands in a frame or within 2 u of one, and a zone has as many lamps as without frames. One exception: a passage whose torches already stand as close as they may loses one to a frame (corpus case `dungeon_big`, 59 lamps for 60).
- [x] The player's map draws the same lines with and without them.
- [x] A spec saved before this change builds the same bytes, and dressing it again adds no frame. After a room is widened the frames follow, and the page lists the passage as changed.
- [x] `tests/test_passage_frames.py` (new) holds all of the above from plans and meshes, and in one slow test, through `shared_results`, `judge_walk` passed and `closed_report` with 0 gaps and 0 places to see out on fortress 2, tomb 2, ice keep 2, war city 4 and mine 3 (16 rooms, graph, moderate).
- [x] The new numbers are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json), in a block of their own: how long a cut block and a door frame's stone are laid. The planks' are in the `rail` block already ([task 11](11-rail.md)); the iron's length is its recipe's (`params["length"]`).
- [x] `tests/test_wall_texel.py` and `tests/test_texel_density.py` leave frames out by where they stand, as they do rails (`rail_footprints`, `face_inside` in `tests/pbt_helpers.py`), never by their material: doorways wear the same ones. `tests/test_wall_textures.py` and `tests/test_pack_textures.py` keep lists by hand that must name the new material and its pack.
- [x] One `Behaviour:` commit records the corpus, the byte pins and the material snapshot again. The draft moved 32 of 47 cases and 15 pins, all with frames, and the snapshot only gained lines; a case without a frame may not move.
- [x] Before and after pictures, looked at and described in the commit body: a fortress, a tomb, an ice keep, a war city, a mine and one uneven tunnel.

## Pitfalls
- Lay them last in `add_corridor`, before the junctions: `_trim_door_ends`, `_wrap_reveals`, `_lay_corridor_grid`, `_lay_door_sills`, `_add_corridor_flood` and `_cover_hall` cut the passage's faces again. `scripts/check_passage.py` lists what `add_corridor` may call, and `scripts/check_mesh.py` which function lives where.
- Build only the faces that show, and end them on the passage's own planes. A solid sunk half a unit into the wall came out in the room or the stair tower behind it.
- A face wound the wrong way passes the walk and the gap check: only `closed_report(...).see_out` finds it.
- In a winding tunnel hold the walls back after `_cut_corners`, and ask each wall by its own edge: a section near a turn is slanted.
- Tell timber by its name (`stonework.TIMBER`): its recipe is only a stand-in and says dressed stone.
- `_drop_unused` in `generators/wall_styles.py` removes a frame's material that no room's door wears: a passage's must stay.
- Decor counts a wall in the door frame's picture as wall to hang things on: tell `corridor_contexts` where the frames stand. `transitions._doorways` must know them too, or a giant's zone (seed 2001) fails the wall seam test.
- Slope the top of a foot block. A flat one 1.6 u up is a ledge to the walk check, and the map draws two lines a frame.
- Never store where a frame stands: a resize would leave it behind.

## Result

✔ 4fb06b7d · 6912 passed; the quick run also had 3 failed, mended afterwards in 4fb06b7d; gate and full: lead batch
