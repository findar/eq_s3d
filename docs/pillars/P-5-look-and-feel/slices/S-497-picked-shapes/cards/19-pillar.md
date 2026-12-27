# 19 — The picked pillar

Index entry: [`tasks.md`](../tasks.md) task 19. Same branch as [tasks 10](10-block.md) and [12](12-platform.md), in a commit of its own after them.

## Goal
[S-497-Req-11](../requirements.md#s-497-req-11). The owner's pick a ([decision 11](../archive.md#decisions)): in a laid hall brick between a stone foot and a moulded stone cap, in rock and ice a natural column that widens at both ends. They are `foot_and_cap` and `flared_rock` in [`candidates/pillars.py`](../candidates/pillars.py); the other four stay behind.

## What there is
A pillar is its outline pulled up to the roof, in the wall's own picture. Three dungeons of each theme hold 461, in three rooms of ten: 305 between laid walls and 156 between raw rock or ice, 9 to 16 u wide and 21 to 60 u high. [Step 500's branch](../../S-500-misfits/tasks.md) stands more of them, on bare floors.

On 2026-12-26 the pick this one replaced, an eight-sided column, was built in the generator as a trial: 16 dungeons before and after, and 2,766 pillars of eight races as shapes alone, with no fault left. All that a pillar needs round its shape is in that draft: the roof over it, the bed under it, water, a near neighbour, the readers that would take its ledges for floor, the map. The worker's brief names the patch. Keep that, and put the picked shapes in place of its `column` and `hewn`.

## Done when
- [x] `generators/shapes/pillars.py` (new) makes both shapes from the pillar's outline, its room and nothing else; it knows no material. All sizes are a human's and grow with the pillar's own width. The head hangs from the lowest roof over its whole outline and runs on into a roof that slopes, never over the room's top; in rock the widest ring follows the roof. The foot goes down to the bed of a sunken floor, and in a flooded room it is measured from the water. Two heads keep 0.3 u apart.
- [x] What it wears goes by the wall. Raw rock, clay or ice: the wall's own picture, whatever the floor is. An iron wall: a body in its plates, the foot and the cap in the black casing its doors have, each rivet round ([task 20](20-passage-frames.md) lays the same casing: use its function if it is in, and say so if it isn't). Any other: a body in the room's stone wall (`wall_base` where it has one, so a room of bones gets pillars of the tomb's stone), the foot and the cap in the stone of its door frame. No plan gains a material, and a saved zone that lacks one keeps its plain pillars.
- [x] The body's brick is whole. Each side begins at the picture's left edge and ends on the upright joint nearest its own width, with whole courses up; where that would change the picture's size by more than a third (a short side of an eight-cornered pillar) the last brick is cut instead. Both are read from the picture, as a carved band's place is (`courses` and `perpends` in [`generators/textures/matched.py`](../../../../../../generators/textures/matched.py)), so a new pack's picture works too. In all seven laid sets of the painted pack the left edge is a joint. Reckoned over 1,469 sides of 33 dungeons, half of them come within a tenth or so of the wall's own size, and the courses within a sixth. A picture with no courses keeps its own size.
- [x] Nothing reads any part of a pillar as floor: not the shoulder of its foot (it rises 35 degrees, under the walk check's 40), nor the top of its cap. Every room's `RoomContext.to_dict()` is the same as with plain pillars, no face of one can be stood on, and the map draws no ledge line round one on unbroken floor.
- [x] At most 0.5 u outside its outline up to 9 u high and 1.5 u above that, its body at most 1.5 u inside, all at a human's size; at most 70 triangles, not counting the rows of its body and its two hidden ends.
- [x] `tests/test_pillars.py` (new) holds all of the above over the twelve themes at seeds 1 to 3, and again with gnolls, ogres and frogloks: closed, every face turned out, the head at the roof all round, the foot at the floor or the bed. It fails on master.
- [x] One fresh dungeon of each theme passes `judge_walk`, and `closed_report` gives 0 gaps, 0 places to see out and 0 cracks. The numbers go in the commit body.
- [x] [`tests/test_wall_texel.py`](../../../../../../tests/test_wall_texel.py) lets a pillar's sides off by place, not by material, and still holds them between two thirds and one and a half of the wall's size.
- [x] The new numbers are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json); the stone's own size is [task 10's](10-block.md).
- [x] The corpus differs only in the cases that hold a pillar (31 of 47 in the trial): faces, light, preview and counts, and no line of a `.zon` or a spec. `python scripts/record_rooms.py --check` and `python scripts/material_snapshot.py --check` say the same as before this commit.
- [x] Before and after pictures, looked at and described in the commit body. At these seeds, or at the nearest room like it where a branch before this one moved the pillars: fortress 3 `room_7`, wizard's lair 3 `room_2`, temple 2 `room_4` (two pillars 1.3 u apart), tomb 1 `room_8` (bones), war city 3 `room_12` (iron) and `room_13` (over a pit), ice keep 3 `room_8`, lava forge 3 `room_10`, mine 3 `room_3` (in water), sunken ruin 1 `room_15` (a steep roof).

## Pitfalls
- A laid pillar needs the sloping roof too: a race's roof slopes over 306 of 397 of them (gnolls, ogres, frogloks).
- A head half a unit past the roof's highest point makes the walk check refuse the zone with an open seam. A roof within 0.02 u of its highest counts as level with it, or a sliver is left.
- One function gives the height of the lowest ledge to the shape and to every reader. Two that differed by 0.01 u changed decor's floor in two rooms.
- Readers work out raised floor in four places: `feature_top_faces`, `build_walk_surface`, `_clear_at` and `_clear_points`. In the walk surface a pillar stays solid, as a boulder does. The floor is cut along the foot, not the plan, in `_feature_solids` and in the map's `with_solids`.
- Don't ask `stone_of` for a pillar: on a rock floor it names the floor's rock.
- Fit a rock picture round a column only where that changes its size by a quarter or less; else it keeps its size and breaks once, at the sharpest corner. Stretched 1.49 times it looked smeared.
- Keep the body's rows of about 14 u: the game's light is one colour a corner.
- A short pillar (one with a height of its own) stays as it is.
- A test's hand-made zone often names no door frame's stone, so its pillars stay plain and the test proves nothing about the shape.
- The foot's square corner stands 0.64 u out, past the 0.5 u decor keeps off: 2 props in 36 dungeons touched one. Leave it.

## Result

✔ d8a047f5 · quick tier: `7074 passed, 7 xfailed, 10 warnings in 881.02s (0:14:41)`; gate and full: lead batch. Past the 70 triangles: a rock column under a sloping roof takes 80 counting the neck above the roof; the test leaves out that neck and a sunken foot's courses. A placeholder build reads each pillar wall's joints from the painted recipe (about 1.1 s more on test_y7's 30 rooms; the recipe build adds 0.07 s). Mended after that tier: only two gallery preview pictures of the roof art (`819a10ea`).
