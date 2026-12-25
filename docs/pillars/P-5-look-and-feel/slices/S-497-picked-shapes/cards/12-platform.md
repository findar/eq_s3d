# 12 — The picked platform

Index entry: [`tasks.md`](../tasks.md) task 12.

## Goal
[S-497-Req-7](../requirements.md#s-497-req-7), in the style recorded in [`archive.md`](../archive.md#decisions).

## Done when
- [ ] Every dais and its steps are built in the picked style by functions in `generators/shapes/platform.py`, from the outline, the height, the side its steps are on and the pictures they are given. They use [task 10's](10-block.md) parts and know nothing of thrones or themes.
- [ ] The outline, the height, the steps' heights and depths are the ones the layout gave, so no room, walk, prop or marker moves: the corpus differs in the faces of daises only, and the commit body says so with the counts.
- [ ] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) still finds the platform's top and its treads, and what reads them (decor, markers, the walk gate) finds the same ground.
- [ ] `tests/test_platforms.py`, on plans of a wizard's lair, a lava forge, a tomb and a warren: no side or step front wears the room's wall picture; the top's edge wears another picture than its middle or has a lip; a step's front shows whole stones; the platform has no open edge; the walk gate climbs it. It fails on master.
- [ ] Any new part or number is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] The commit body says how many triangles a platform gains: at most 4 for each corner of its outline and 6 a step.
- [ ] Before and after pictures of the places of [task 8](08-blocks-rails.md), from below and from on top, looked at, and described in the commit body.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- A platform may stand against a wall or in a corner: no course runs along a side nobody can see.
- Steps are cut into the platform's side or stand before it (`_add_dais_steps`): look at both.
- A long platform needs its picture to run on round the outline, as a room's walls do (`mesh/rooms._loop_runs`).
- The steps down into a sunken floor (`_add_sunken_steps`) stay as [step 494](../../S-494-stone-edges/cards/03-sides.md) leaves them.

## Result
