# 11 — The picked rail

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
[S-497-Req-6](../requirements.md#s-497-req-6), with the shape recorded in [`archive.md`](../archive.md#decisions).

## Done when
- [ ] A stairwell's rail and a bridge's are built in the picked shape, from the same functions in `generators/mesh/bridges.py`. A bridge's rail has a thickness and a top.
- [ ] No rail wears its wall's picture, in any theme.
- [ ] What stops a player is what stopped one before: the clear panel over a well, the height a step can't climb on a bridge. The walk gate passes on the twelve random zones.
- [ ] Tests hold both, on a well and on a bridge: the rail's material is not the wall's, its picture is laid along the part, not by the world, and the bridge's rail is closed. They fail on master.
- [ ] Any new part or number is in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] Before and after pictures of a wizard's lair stairwell and a cave's bridge, looked at, and described in the commit body.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- The gaps at the feet of a stair rail's posts are [step 489's](../../../../P-2-traversable/slices/S-489-closed-rooms/cards/03-feet.md) to close: if it has landed, keep them closed.
- A bridge narrows by its rails' thickness: put it on the outside of the deck, not on the walk.

## Result
