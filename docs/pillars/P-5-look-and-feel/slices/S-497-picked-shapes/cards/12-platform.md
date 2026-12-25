# 12 — The picked platform

Index entry: [`tasks.md`](../tasks.md) task 12. Same branch as [task 10](10-block.md), in a commit of its own after it.

## Goal
[S-497-Req-7](../requirements.md#s-497-req-7). The pick ([`archive.md`](../archive.md#decisions), decision 5): **sides that lean in under a cap one step high, a course of cut stone along the top's edge and along each tread's front, and flat step fronts**. The shapes are `platform_body`, `platform_top` and `steps` in [`candidates/blocks.py`](../candidates/blocks.py), style c but for the steps' fronts, which are style b's (`RISERS["b"]`). They were tried on all 61 daises of the twelve random zones (4 to 20 corners, 5.1 to 8.2 high) with no fault. On natural ground the same shape is hewn, uneven, with no courses.

## Done when
- [ ] Every dais and its steps are built in that shape by functions in `generators/shapes/platform.py`, from the outline, the height, the side its steps are on and what they wear. They use [task 10's](10-block.md) `generators/shapes/courses.py` and know nothing of thrones or themes. The material comes from `stone_of`, as a plinth's does; the top inside its border stays the floor's paving.
- [ ] The outline, the height, the steps' heights and depths are the ones the layout gave, so no room, walk, prop or marker moves: the corpus differs in the faces of daises and in the materials added for them, and the commit body says so with the counts.
- [ ] The steps run back into the leaning side, so nothing shows between them (`reach_back`).
- [ ] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) still finds the platform's top, its border and its treads, and what reads them (decor, markers, the walk gate) finds the same ground.
- [ ] `tests/test_platforms.py`, on plans of a wizard's lair, a lava forge, a tomb and a warren: no side or step front wears the room's wall picture on a laid floor; the top's edge wears another picture than its middle; a step's front shows whole stones; no open edge that can be seen (the steps' back stands open inside the platform); the walk gate climbs it. It fails on master.
- [ ] Any new part or number is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] The commit body says how many triangles a platform gains: at most 4 for each corner of its outline and 6 a step.
- [ ] Before and after pictures, looked at and described in the commit body: the six places of the candidate sheet, from below and from on top, and one platform in a war city.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. One quick tier under the lock for both tasks; gate and full: lead batch.

## Pitfalls
- A platform may stand against a wall or in a corner: no course runs along a side nobody can see.
- Steps are cut into the platform's side or stand before it (`_add_dais_steps`): look at both.
- A long platform needs its picture to run on round the outline, as a room's walls do (`mesh/rooms._loop_runs`).
- The steps down into a sunken floor (`_add_sunken_steps`) stay as [step 494](../../S-494-stone-edges/cards/03-sides.md) leaves them.
- On bare rock the top's edge looks as it does today, seen from on top. That was so in all five styles, and the owner saw it.

## Result
