# Archive — S-43 Feature tops

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Feature tops draw from above: Short Feature tops draw from above (P-5-41) | `1d6bd2b0` |
| 2 | Gate, bands and time: Decisions and follow-ups for Feature tops; Recapture the Theme Tomb golden for the Feature tops | `8f6e5b53`, `137ee150` |
| 3 | Acceptance section: Acceptance file for Feature tops | `50bbb9cb` |
| 4 | The look: retired 2026-12-23: its tests prove it | — |

## Decisions

1. **Feature tops are step 43** (2026-11-29: a short pillar used as a dais sometimes has no top texture; queued the same day). It waits for step 38 task 2 and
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

## Notes

- Not looked at in 3D when it landed. The look was retired on 2026-12-23 for the tests that prove it, so nothing is filed.
