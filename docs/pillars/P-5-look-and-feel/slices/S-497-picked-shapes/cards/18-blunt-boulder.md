# 18 — A boulder with a blunt top

Index entry: [`tasks.md`](../tasks.md) task 18. Same branch as [step 493's task 7](../../S-493-roofs-match-walls/cards/07-roof-picture.md) and [step 500's task 16](../../S-500-misfits/cards/16-lava-cause.md), after both.

## Goal
[S-497-Req-1](../requirements.md#s-497-req-1). A boulder still looks like two rocks grown together, and no longer like folded paper.

## What there is
[Task 3](03-boulder.md) built the owner's pick as two cones: from the foot straight up to a ring of three or four corners, then to one sharp peak, with a cleft that comes down to a quarter of the height. In [two](../../../../../acceptance/RESULTS-2026-12-26-faults.md) [looks](../../../../../acceptance/RESULTS-2026-12-26-trial.md) judges marked a boulder at once in five pictures of 264, and four judges who knew nothing of each other wrote nearly the same words: "folded paper hats" (two of them), "a crumpled tent", "a rock shaped like a small tent". The picture runs into streaks in the narrow cleft.

Seven shapes were drawn on twelve of the 58 boulders of eight trial dungeons. The best reads as weathered rock from every side: its sides stand steep to a wide shoulder, close in over it to a low crown, and end in a blunt top.

## Done when
- [ ] `_one_rock` in [`generators/shapes/boulder.py`](../../../../../../generators/shapes/boulder.py) laces the foot to a shoulder, the shoulder to a crown and the crown to a peak just over it. The shoulder has 5 corners on the big rock and 4 on the small one, 0.80 to 0.92 of the way out to the foot's edge and 0.44 to 0.66 of the rock's height up; the crown 4 and 3 corners, 0.52 to 0.72 of the way out to the shoulder's own edge and 0.86 to 0.96 up. The cleft stands 0.46 of the height up, and the small rock is 0.58 of the big one's height. The trial's code is named in the worker's brief: take it over, tidied, its numbers named as this file names its others.
- [ ] A crown's corner is measured against the shoulder's edge, not the foot's: against the foot's, one boulder in three can't be laced.
- [ ] What made tall rocks blunt (`TALL_CROWN_SPREAD`, `TALL_CROWN_HEIGHT`, `TALLNESS`, `_crown_ranges`) is gone: every rock is blunt now.
- [ ] [`tests/test_boulders.py`](../../../../../../tests/test_boulders.py): at most 48 triangles (the trial's have 42 to 47; today's 26 to 30); `test_a_low_boulder_keeps_the_faces_it_had` goes, since every boulder changes; `test_a_tall_rock_has_a_blunt_top` becomes one for every rock, low and tall: the ring of corners under the peak stands at least 0.84 of the rock's height up, and at least a third of the way out to the foot's edge. It fails on master. The rest of the file holds as it is.
- [ ] A new test laces every boulder of the cave, the warren and the mine it has, 20 random streams each, without an error.
- [ ] The outline on the floor is the one the layout gave it, so no room, walk, prop or marker moves: the corpus differs in boulder faces only. One `Behaviour:` commit, the corpus and pins recorded again; the body gives the triangles it adds.
- [ ] Before and after pictures, looked at and described in the commit body: a mine (seed 835880764) and a warren (seed 703107959), two boulders each, from where a player stands.

## Pitfalls
- The walk check reads a boulder's steep faces from 3 u up. The trial's shape passed it in 36 dungeons, three of each theme, with 0 to 11 boulders each.
- `_lace` asks both rings to run counter-clockwise and the inner one to lie inside the outer: a crown that sticks out of its shoulder fails there with "cannot be laced".
- [Step 500's task 15](../../S-500-misfits/cards/15-floors-pools-rubble.md) changes the material a boulder wears, on another branch. Don't touch `_add_features`.

## Result
