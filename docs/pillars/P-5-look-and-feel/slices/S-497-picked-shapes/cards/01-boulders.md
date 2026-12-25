# 1 — Five boulders to pick from

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-497-Req-4](../requirements.md#s-497-req-4) for boulders.

## Done when
- [x] Five ways to turn a boulder's floor outline and height into a rock, as one small Python file in this slice's `candidates/`, each a function of the outline, the height and a random stream. They differ in kind, not in size: for example a low weathered hump, a split block, a leaning slab, two rocks grown together, a broken stump. Each keeps the outline at the floor, has at most 30 triangles, and has no face that leans out over a player.
- [x] Each drawn in the same three places, from the same point a player can stand at ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)): a cave, a warren and a mine, two or more boulders in view, in the rock picture the room's boulders wear.
- [x] One sheet in your scratch folder, six rows: the five, lettered a to e, and today's block.
- [x] Your report says which you would pick and why.

## Pitfalls
- A boulder's picture is the wall's. On a sloped face it must keep its size: work its place out from the face, not from above.
- The tomb and the temple have boulders too, and their rock is a picture of set stones ([P-5-418](../../../OPEN.md#p-5-418)): don't judge a shape there.

## Result

✔ b309fcbd · sheet looked at; 51 built outlines at 100 seeds each, 0 faulty (triangles, fronts, foot, open edges)
