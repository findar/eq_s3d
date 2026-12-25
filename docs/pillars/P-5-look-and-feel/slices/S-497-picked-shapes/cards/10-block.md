# 10 — The picked block

Index entry: [`tasks.md`](../tasks.md) task 10. Same branch as [task 12](12-platform.md), in a commit of its own before it.

## Goal
[S-497-Req-5](../requirements.md#s-497-req-5). The pick ([`archive.md`](../archive.md#decisions), decision 5): **leaning sides under a moulded cap**; on natural ground, a stump hewn from the rock, uneven, with no courses. They are style c of `paved_block` and `hewn_block` in [`candidates/blocks.py`](../candidates/blocks.py), with the small functions they call. They were tried on all 52 plinths of the twelve random zones (4 to 9 corners, 3.0 to 12.1 high): 18 to 44 triangles, no fault, and `--check` there says what a fault is. Take style c over, tidied; the other four stay behind.

## Done when
- [ ] Every plinth is built in that shape by one function in `generators/shapes/plinth.py`, from its outline, its height and what it wears. It knows nothing of altars or themes. What a platform needs too (an outline moved in or out, a band of whole stones between two rings, a level face) are functions of their own in `generators/shapes/courses.py`, for [task 12](12-platform.md) to call.
- [ ] What it is cut from comes from `stone_of` in `generators/stonework.py` ([task 11](11-rail.md)), and the plan adds the material to the spec as it does for rails, only where a room has a plinth. Rooms in a saved zone that names none keep the wall's material.
- [ ] The outline on the floor and the height of the top are the ones the layout gave, so no room, walk, prop or marker moves: the corpus differs in plinth faces and in the materials added for them, and the commit body says so with the counts.
- [ ] Stones are whole, up and along, on every side. A course is about 2.6 u high at a human's size and grows with the race (`semantics.texture_scale`); the numbers are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) finds every up-facing face of a plinth, the foot's ledge too, so nothing reads it as floor.
- [ ] `tests/test_plinths.py`, on plans of a wizard's lair, a lava forge, a tomb, an ice keep and a warren: the foot is the outline, the top is level and at its height, no side wears a wall's picture on a laid floor, no open edge, every face turned out, at most 44 triangles. It fails on master.
- [ ] Before and after pictures, looked at and described in the commit body: the six places of the candidate sheet, and one block in an ice keep and one in a war city, which the sheet didn't show.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean.

## Pitfalls
- [Task 3](03-boulder.md) gives boulders a function of their own in the same place in `_add_features`: follow its way of doing it, its random stream too.
- In a tomb's bone room a plinth wears the skulls today, cut off at its top. That goes with the wall's picture.
- Decor stands props on a plinth's top and beside its foot: look at one altar with its prop on.
- The hewn stump's top is smaller than its foot by up to 1.8 u a side: a prop that stood on the old top's edge must still stand on stone, or keep to the middle.

## Result
