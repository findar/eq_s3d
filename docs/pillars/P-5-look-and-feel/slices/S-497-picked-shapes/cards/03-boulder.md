# 3 — The picked boulder

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-497-Req-1](../requirements.md#s-497-req-1) and [S-497-Req-2](../requirements.md#s-497-req-2), with the shape recorded in [`archive.md`](../archive.md#decisions).

The shape is d, two rocks grown together: `grown(outline, height, rng)` in [`candidates/boulders.py`](../candidates/boulders.py), with the small functions it calls. It was tried on all 51 boulders of the twelve random zones, a hundred seeds each, with no fault: `--check` there says what a fault is. Take it over as it is, tidied; the other four shapes stay behind.

## Done when
- [ ] Every boulder is built in the picked shape, each a little different. The rock's corners and faces come from one function in `generators/shapes/boulder.py`, from its floor outline, its height and a `random.Random` seeded with a text of the room's id and the outline's points: the same seed gives the same rock, another zone another. The mesh builder and the readers below call that one function.
- [ ] The outline on the floor is the one the layout gave it, so no room, walk, prop or marker moves: the corpus differs in boulder faces only, and the commit body says so with the counts.
- [ ] `feature_top_faces` in [`generators/shapes/tops.py`](../../../../../../generators/shapes/tops.py) finds every up-facing face of a boulder, sloped ones too, so the walk gate, the room context and decor read none of it as floor. It goes by one level top today. `tests/test_boulders.py` holds it, and `tests/test_geometry_feature_tops.py` keeps its flat-top checks for plinths and short pillars only.
- [ ] At most 30 triangles a boulder. A player can't stand inside one, or be caught under one.
- [ ] `tests/test_boulders.py`, on rooms of a cave, a warren and a mine: the foot is the outline, no side is upright all the way up, the top is not one level face, and the shape has no open edge. It fails on master.
- [ ] `tests/test_boulders.py` also holds what `--check` held: at most 30 triangles, every face turned out, the foot on the outline, no open edge.
- [ ] The twelve random zones, built with your code by [the measuring kit](../../S-494-stone-edges/design.md#6-measuring): no boulder has upright sides and a flat top, from 51. The rule: at least 90% of its side faces' area is upright (the normal's z under 0.05), and the faces on top are all at one height, to 0.05 u.
- [ ] `candidates/boulders.py` is deleted once [task 8](08-blocks-rails.md), which follows its pattern, is in.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- `_add_features` in `generators/mesh/features.py` is given no random stream, and a new method on the builder would need a line in `generators/geometry.py`, which is not yours: call the new function as a plain one.
- The walk gate reads a feature's box and height ([`analyzer/traverse.py`](../../../../../../analyzer/traverse.py), `check_features`): a lower top must not turn a boulder into a step.
- Decor that leans on a boulder reads its outline: look at one such room.

## Result
