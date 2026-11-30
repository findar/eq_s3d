# 7 — Decor drops a prop that cuts floor

Index entry: [`tasks.md`](../tasks.md) task 7. Added by the lead, 2026-11-29, on the user's call for the
partial-rebuild outdoor_dungeon seed 2 case: "Drop the prop for now".

## Goal
When decor places a Prop, the build runs the gate's own footprint test (`analyzer.footprints.check_room_props`,
shared, not re-implemented) against the room's floor. A Prop that would cut floor is dropped (not nudged, not counted
as placed) and recorded, so the user sees it. With no cut every draw stays where it was.

## Done when
- [x] The partial-rebuild outdoor_dungeon seed 2 case passes, the test and its pin unchanged:
      `python -m pytest tests/test_partial_rebuild.py -q`.
- [x] Builds whose Props cut no floor are byte-identical (the pinned decor cases, or the decor sweep, against the base).
- [x] P-2-4's decor cases are run and reported: warren classic flat 23 s490919952, warren classic flat 26
      s1205085953, cave classic moderate 8 s1728424002 (no widening for the ones that aren't footprint cuts).
- [x] The quick tier, `-m gate` and the full suite pass under `scripts/heavy.py`.

## Pitfalls
- The gate's check stays exactly as it is ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Design calls already settled").

## Result
✔ f19892b · 4689 passed
