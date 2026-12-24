# 8 — The stone band runs whole round the room

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-487-Req-7](../requirements.md#s-487-req-7). Look 487.3 failed on the band's shape, not its picture. Seen in the look's rooms (tomb, graph layout, 12 rooms, `room_1` at seeds 3, 5, 6 and 15):

- the band stops and starts instead of running on round the room;
- at the room's corners its angle distorts the skulls and the rope;
- part of the band does not show the pattern;
- where the ceiling curves, the band and the curve meet badly.

Find each cause on the mesh first and report it, with a proposed fix, before changing the band. The band is laid as the wall's cap in `generators/mesh/rooms.py`; the accepted picture `craft_trim_skulls_wall` does not change.

## Done when
- [ ] The commit message gives the measured cause of each of the four faults.
- [ ] `python -m pytest tests/test_wall_bands.py -q` passes with a check on the mesh of the four rooms, which fails on the old code: round each banded wall the band has no gap but where an opening or an accepted cause breaks it, and its picture's scale stays within a stated bound of the rest of the band's at corners.
- [ ] A render of a corner and of the ceiling's curve, before and after, seen by the lead.
- [ ] Look 487.3 in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md) is rewritten for the fixed band and says where to stand.
- [ ] A `Behaviour:` commit that re-records only what it moves and names those builds and why; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Phase 5 holds the file: change only the band's functions, and keep clear of `_surround_doors` ([step 483 task 11](../../S-483-accepted-packs/tasks.md) edits it).
- Other rooms' caps share the code: say which builds move, and look at one that is not an ossuary.
- Record only when the lead says so: other branches record the same goldens.

## Result
