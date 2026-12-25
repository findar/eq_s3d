# 10 — The picked block

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
[S-497-Req-5](../requirements.md#s-497-req-5), with the shape recorded in [`archive.md`](../archive.md#decisions).

## Done when
- [ ] Every plinth is built in the picked shape by one function in `generators/shapes/plinth.py`, from its outline, its height and the pictures it is given. It knows nothing of altars or themes.
- [ ] The outline on the floor and the height of the top are the ones the layout gave, so no room, walk, prop or marker moves: the corpus differs in plinth faces only, and the commit body says so with the counts.
- [ ] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) finds every up-facing face of a plinth, a foot's or a tier's too, so nothing reads it as floor.
- [ ] `tests/test_plinths.py`, on plans of a wizard's lair, a lava forge and a tomb: the foot is the outline, the top is level and at its height, no side wears a wall's picture, the shape has no open edge, at most 44 triangles. It fails on master.
- [ ] Any new part or number is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] Before and after pictures of the three places of [task 8](08-blocks-rails.md), looked at, and described in the commit body.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- [Task 3](03-boulder.md) gives boulders a function of their own in the same place in `_add_features`: follow its way of doing it.
- [Task 12](12-platform.md) builds platforms in the same style: make the cap, the foot and the step of stone sizes functions it can call.
- In a tomb's bone room a plinth wears the skulls today, cut off at its top. That goes with the wall's picture.
- Decor stands props on a plinth's top and beside its foot: look at one altar with its prop on.

## Result
