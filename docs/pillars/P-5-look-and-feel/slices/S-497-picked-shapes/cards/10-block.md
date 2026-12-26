# 10 — The picked block

Index entry: [`tasks.md`](../tasks.md) task 10. Same branch as [task 12](12-platform.md), in a commit of its own before it.

## Goal
[S-497-Req-5](../requirements.md#s-497-req-5). The pick ([`archive.md`](../archive.md#decisions), decision 5): **leaning sides under a moulded cap**; on natural ground, a stump hewn from the rock, uneven, with no courses. They are style c of `paved_block` and `hewn_block` in [`candidates/blocks.py`](../candidates/blocks.py), with the small functions they call. They were tried on all 52 plinths of the twelve random zones (4 to 9 corners, 3.0 to 12.1 high): 18 to 44 triangles, no fault, and `--check` there says what a fault is. Take style c over, tidied; the other four stay behind.

## Done when
- [ ] Every plinth is built in that shape by one function in `generators/shapes/plinth.py`, from its outline, its height and what it wears. It knows nothing of altars or themes. A plinth has an underside too, facing down on what it stands on, which the candidate leaves out: the walk gate refuses a room with an edge only one face uses (`_open_seam` in `analyzer/traverse.py`). What a platform needs too (a stone's size and how many go along a side, an outline moved in or out, a band of whole stones between two rings, a level face) are functions of their own in `generators/shapes/courses.py`, for [task 12](12-platform.md) to call; [tasks 14](14-rim.md) and [15](15-steps-posts.md) call the first.
- [ ] What it is cut from comes from `stone_of` in `generators/stonework.py` ([task 11](11-rail.md)), and the plan adds the material to the spec as it does for rails, only where a room has a plinth. Rooms in a saved zone that names none keep the wall's material.
- [ ] The outline on the floor and the height of the top are the ones the layout gave, so no room, walk, prop or marker moves: the corpus differs in plinth faces and in the materials added for them, and the commit body says so with the counts.
- [ ] Stones are whole, up and along, on every side. A course is about 2.6 u high at a human's size and grows with the race (`semantics.texture_scale`); the numbers are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) finds every up-facing face of a plinth, the foot's ledge and the leaning sides too, so nothing reads it as floor. Those faces stay in the walk gate's walls (`solid` in `build_walk_surface`, [`analyzer/traverse.py`](../../../../../../analyzer/traverse.py)), as a boulder's do since [task 3](03-boulder.md). Taken out, as a flat top over its lid is, they leave an open seam and the gate refuses the room, and a hewn stump would stop no one.
- [ ] `tests/test_plinths.py`, on plans of a wizard's lair, a lava forge, a tomb, an ice keep and a warren: the foot is the outline, the top is level and at its height, no side wears a wall's picture on a laid floor (but in a room walled in ice, where `stone_of` hews the block from the wall), no open edge, every face turned out, at most 44 triangles, not counting the underside. It fails on master.
- [ ] Before and after pictures, looked at and described in the commit body: the six places of the candidate sheet, and one block in an ice keep and one in a war city, which the sheet didn't show.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean.

## Pitfalls
- [Step 496's task 3](../../S-496-theme-materials/tasks.md) laid the warren out anew after the sheet was drawn. The sheet's block on bare rock (seed 1718275279, `room_11`) is still there, in another place in its room: aim the picture anew.
- [Task 3](03-boulder.md) gives boulders a function of their own in the same place in `_add_features`: follow its way of doing it, its random stream too.
- A plinth may stand on a platform: a shrine's altar, a throne's block (6 of the 52). Its height then counts the platform's too, and today it is built up from the room's floor, through the platform. Build the shape from the platform's top, or its foot and its first course are buried in there.
- The cap is a low ceiling over a strip of floor 0.45 u wide round every plinth under about 6 u high, so the walk gate cuts that strip off. Its face counts move in the corpus for that, and a verdict could flip in a tight place: say so if one does.
- In a tomb's bone room a plinth wears the skulls today, cut off at its top. That goes with the wall's picture.
- The part `shapes` may import `model` and `scene` only (`scripts/parts.toml`; an import inside a function counts). So `plinth.py`, `courses.py` and `platform.py` are handed what they need from elsewhere: laid or hewn, the stone's size in its picture, the race's scale, a platform's steps (`dais_steps`, `step_plans` and `spans_walls` are in `generators/geometry.py`). `feature_top_faces` can't ask for those either, and no caller hands them over: it can go by place, an up-facing face over the plinth's outline and its cap's edge, above what the plinth stands on.
- Decor stands nothing on a plinth: it keeps every prop half a unit off its outline (`_on_feature` in `generators/decor/placement.py`). The cap stands out nearly that far (0.45 u at a human's size), so keep it under half a unit for a big race too, and look at one altar with props round it, in a zone built with decor (it is off by default).
- The hewn stump's top is smaller than its foot by up to 1.8 u a side. Nothing stands on it, so nothing has to move.

## Result
