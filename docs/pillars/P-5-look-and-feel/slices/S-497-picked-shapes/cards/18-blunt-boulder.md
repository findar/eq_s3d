# 18 — A boulder with a blunt top, and one picture over it

Index entry: [`tasks.md`](../tasks.md) task 18. Same branch as [step 493's task 7](../../S-493-roofs-match-walls/cards/07-roof-picture.md) and [step 500's task 16](../../S-500-misfits/cards/16-lava-cause.md), after both.

## Goal
[S-497-Req-1](../requirements.md#s-497-req-1). A boulder still looks like two rocks grown together, no longer like folded paper, and its rock picture runs on over its edges.

## What there is
[Task 3](03-boulder.md) built the owner's pick as two cones: from the foot straight up to a ring of three or four corners, then to one sharp peak, with a cleft that comes down to a quarter of the height. In [two](../../../../../acceptance/RESULTS-2026-12-26-faults.md) [looks](../../../../../acceptance/RESULTS-2026-12-26-trial.md) judges marked a boulder at once in five pictures of 264, and four judges who knew nothing of each other wrote nearly the same words: "folded paper hats" (two of them), "a crumpled tent", "a rock shaped like a small tent". The picture runs into streaks in the narrow cleft.

Each face also wears the picture from a place and a slant of its own (`_picture_place` in [`generators/mesh/features.py`](../../../../../../generators/mesh/features.py)), so it breaks at nearly every edge: at 866 of the 1,232 edges of 34 boulders by more than a twentieth of a picture. Two checkers of the trial marked that in five more pictures ("patchwork"). The blunt shape has half as many faces again, so more edges to break at.

Several shapes were drawn on twelve of the 58 boulders of eight trial dungeons. The best reads as weathered rock from every side: its sides stand steep to a wide shoulder, close in over it to a low crown, and end in a blunt top.

## Done when
- [x] `_one_rock` in [`generators/shapes/boulder.py`](../../../../../../generators/shapes/boulder.py) laces the foot to a shoulder, the shoulder to a crown and the crown to a peak just over it. The shoulder has 5 corners on the big rock and 4 on the small one, 0.80 to 0.92 of the way out to the foot's edge and 0.44 to 0.66 of the rock's height up; the crown 4 and 3 corners, 0.52 to 0.72 of the way out to the shoulder's own edge and 0.86 to 0.96 up. The cleft stands 0.46 of the height up, and the small rock is 0.58 of the big one's height. The trial's code is named in the worker's brief: take it over, tidied, its numbers named as this file names its others.
- [x] A crown's corner is measured against the shoulder's edge, not the foot's: against the foot's, one boulder in three can't be laced.
- [x] What made tall rocks blunt (`TALL_CROWN_SPREAD`, `TALL_CROWN_HEIGHT`, `TALLNESS`, `_crown_ranges`) is gone: every rock is blunt now.
- [x] [`tests/test_boulders.py`](../../../../../../tests/test_boulders.py): at most 48 triangles (the trial's have 42 to 47; today's 26 to 30); `test_a_low_boulder_keeps_the_faces_it_had` goes, since every boulder changes; `test_a_tall_rock_has_a_blunt_top` becomes one for every rock, low and tall: the ring of corners under the peak stands at least 0.84 of the rock's height up, and at least a third of the way out to the foot's edge. It fails on master. The rest of the file holds as it is.
- [x] A new test laces every boulder of the cave, the warren and the mine it has, 20 random streams each, without an error.
- [x] **The picture.** Each of a boulder's two rocks is one piece: cut once, from the cleft up to its peak, opened out round the peak like a cone, and relaxed by the function [step 493's task 7](../../S-493-roofs-match-walls/cards/07-roof-picture.md) makes (`generators/shapes/relax.py`), so that every face keeps its size as nearly as it can. The picture breaks along the cut and where the two rocks meet, and nowhere else. A checker tried it on today's shape: 204 broken edges left of 866, no face drawn out by more than half, and four marked boulders read as one stone. Its two functions are named in the worker's brief: take the method, not the code. The same limits hold here as for the roofs: the same bytes on every run, no SVD, places rounded to 0.0001 of a picture.
- [x] A test in [`tests/test_boulders.py`](../../../../../../tests/test_boulders.py): over the boulders of the cave, the warren and the mine it has, at most a quarter of the edges two faces share are broken by more than a twentieth of a picture, and no face shows the picture at under 0.6 or over 1.5 times its size. It fails on master.
- [x] The outline on the floor is the one the layout gave it, so no room, walk, prop or marker moves: the corpus differs in boulder faces only. Two `Behaviour:` commits (the shape, the picture), the corpus and pins recorded again once, with the second; the bodies give the triangles added and the broken edges before and after.
- [x] Before and after pictures, looked at and described in the commit body: a mine (seed 835880764) and a warren (seed 703107959), two boulders each, from where a player stands.

## Pitfalls
- The walk check reads a boulder's steep faces from 3 u up. The trial's shape passed it in 36 dungeons of all twelve themes (four each of the cave, warren, mine, forge, sanctum and tomb, two each of the rest), with 0 to 11 boulders each.
- `_lace` asks both rings to run counter-clockwise and the inner one to lie inside the outer: a crown that sticks out of its shoulder fails there with "cannot be laced".
- [Step 500's task 15](../../S-500-misfits/cards/15-floors-pools-rubble.md) changes the material a boulder wears, on another branch. Don't touch `_add_features`.
- Relaxed as a whole, with no cut, a boulder's picture stretches badly: the cut is what lets it open.
- If the opened cone doesn't suit the blunt shape, run the picture round the sides like a pillar's, up to the shoulder, and lay the crown from above: what counts is the test, and how it looks from where a player stands.

## Result
✔ e2058316, cc48f43e · recorded 0d4f9185, 5c2f49b5 · quick 6876 passed, 2 pins mended after it and passing alone; gate and full: lead batch
