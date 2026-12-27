# 12 — The picked platform

Index entry: [`tasks.md`](../tasks.md) task 12. Same branch as [task 10](10-block.md), in a commit of its own after it.

## Goal
[S-497-Req-7](../requirements.md#s-497-req-7). The pick ([`archive.md`](../archive.md#decisions), decision 5): **sides that lean in under a cap one step high, a course of cut stone along the top's edge and along each tread's front, and flat step fronts**. The shapes are `platform_body`, `platform_top` and `steps` in [`candidates/blocks.py`](../candidates/blocks.py), style c but for the steps' fronts, which are style b's (`RISERS["b"]`). They were tried on all 61 daises of the twelve random zones (4 to 20 corners, 5.1 to 8.2 high) with no fault. On natural ground the same shape is hewn, uneven, with no courses.

## Done when
- [x] Every dais and its steps are built in that shape by functions in `generators/shapes/platform.py`, from the outline, the height, the side its steps are on and what they wear. They use [task 10's](10-block.md) `generators/shapes/courses.py` and know nothing of thrones or themes. The material comes from `stone_of`, as a plinth's does; the top inside its border stays the floor's paving.
- [x] The outline, the height, the steps' heights and depths are the ones the layout gave, so no room, walk, prop or marker moves: the corpus differs in the faces of daises and in the materials added for them, and the commit body says so with the counts.
- [x] The steps run back into the leaning side, so nothing shows between them (`reach_back`).
- [x] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) still finds no face of a platform: it names the tops that are no floor, and a platform's top, its border and its treads are floor. What reads floor (decor, markers, the walk gate) finds the same ground as before.
- [x] `tests/test_platforms.py`, on plans of a wizard's lair, a lava forge, a tomb and a warren: where `stone_of` dresses the stone, no side or step front wears the room's wall picture, the top's edge wears another picture than its middle, and a step's front shows whole stones (a hewn platform has no border and no courses: its whole top is the rock it is cut from, as `platform_top` draws it: the floor's picture on rock, the wall's on a forge's ash or in a room walled in ice); no open edge: the platform has an underside on the floor, and its steps a back and an underside, all of which the candidate leaves out (the walk gate refuses a room with an edge only one face uses, seen or not: `_open_seam` in `analyzer/traverse.py`); the walk gate climbs it. It fails on master.
- [x] Any new part or number is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [x] The commit body says how many triangles a platform gains: at most 4 for each corner of its outline and 6 a step.
- [x] Before and after pictures, looked at and described in the commit body: the six places of the candidate sheet, from below and from on top, and one platform in a war city.
- [x] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. One quick tier under the lock for the branch's three tasks; gate and full: lead batch.

## Pitfalls
- [Step 496's task 3](../../S-496-theme-materials/tasks.md) laid the warren out anew after the sheet was drawn. The sheet's platform on bare rock (seed 1718275279, `room_15`) is still there, in another place in its room: aim the picture anew.
- Two of the sheet's six places are in the lava forge, drawn while its floor was laid stone. Since [step 500's task 6](../../S-500-misfits/tasks.md) that floor is packed ash, so those platforms are hewn from the wall's rock, top included: your pictures won't look like the sheet there. Say how they do look.
- A platform may stand against a wall or in a corner: no course runs along a side nobody can see.
- Steps always stand before the platform's side, never cut into it (`step_plans` in `generators/geometry.py`): in the middle of the side, or across a stage's whole front from wall to wall (`spans_walls`). Look at both.
- A long platform needs its picture to run on round the outline, as a room's walls do (`mesh/rooms._loop_runs`).
- The steps down into a sunken floor (`_add_sunken_steps`) stay as [step 494](../../S-494-stone-edges/cards/03-sides.md) leaves them: [task 15](15-steps-posts.md) does their fronts.
- On bare rock the top's edge looks as it does today, seen from on top. That was so in all five styles, and the owner saw it.

## Result

✔ d8a047f5 · quick tier: `7074 passed, 7 xfailed, 10 warnings in 881.02s (0:14:41)`; gate and full: lead batch. Platforms lose triangles (40 to 840 a zone) because long sides are no longer split, so the light lies at their corners only. Mended after that tier: only two gallery preview pictures of the roof art (`819a10ea`).
