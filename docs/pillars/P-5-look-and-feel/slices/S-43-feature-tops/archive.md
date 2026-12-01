# Archive — S-43 Feature tops

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Feature tops are step 43** (the user, 2026-11-29: "in certain rooms when we have a shortened pillar which appears to be used for some kind of dais, it doesn't always have a top texture causing issues"; then "Yes, queue it"). It waits for step 38 task 2 and
   step 39 to merge, since it reads and may touch `generators/geometry.py` and `generators/room_context.py`.
2. **A short Feature keeps its down lid and gains an up-facing top; the readers leave the top out by its Feature plan**
   (task 1, `1d6bd2b`). The top is collidable, in the wall material. `geometry.feature_top_faces(tri, up, spec)` marks
   it (its three corners are a shown top's, as float32); `build_walk_surface(spec=...)` reads it as a passable face,
   and `room_context` drops it. Not a flipped lid (every reader would take it for floor) and not `FLAG_PASSABLE`
   (`rof2check`'s collision policy keeps passable for liquid).
3. **Gate, contexts and decor are unchanged** over 22 pinned builds, base vs task 1: same seeds and attempts, gate
   reports, Format_Checker, room contexts and ZON; sidecars differ only in polygon and vertex counts. Bands are
   unchanged by construction: the quality meter reads the spec, which the tops don't touch.

## Follow-ups

1. **Readers without the spec see a short top as floor.** `scripts/room_feature_survey.py` (stock-style, no spec) now
   counts it as raised floor, as stock's are counted: `test_f9` medians moved inside their bands (rough raised
   0.261 to 0.292, hewn temple raised 0.098 to 0.163). Any new caller of `build_walk_surface` on a generated zone
   should pass `spec=`.
2. **Not looked at in 3D yet**; task 4 is the look.
