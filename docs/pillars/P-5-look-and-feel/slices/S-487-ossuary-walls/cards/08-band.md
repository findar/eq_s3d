# 8 — The stone band runs whole round the room

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-487-Req-7](../requirements.md#s-487-req-7) and [S-487-Req-8](../requirements.md#s-487-req-8). Look 487.3 failed on the band's shape, not its picture. Seen in the look's rooms (tomb, graph layout, 12 rooms, `room_1` at seeds 3, 5, 6 and 15):

- the band stops and starts instead of running on round the room;
- at the room's corners its angle distorts the skulls and the rope;
- part of the band does not show the pattern;
- where the ceiling curves, the band and the curve meet badly.

Find each cause on the mesh first and report it, with a proposed fix, before changing the band. The band is laid as the wall's cap in `generators/mesh/rooms.py`; the accepted picture `craft_trim_skulls_wall` does not change.

The band and the ceiling also cut skulls in half, since the wall's picture starts whole at the shelf and the band falls wherever the height puts it. Under a level top, the picture is stretched a little between shelf and band so the band falls on a clean line, one that crosses no skull. The clean lines are numbers in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json), read by a helper outside the held files. Under a curved top no stretch can do it. One way is to stop the bones and the band at a level line where the curve starts, with the tomb's brick above. Draw that beside one or two others for the owner to pick from, before anything is recorded.

## Done when
- [x] The owner has picked how a wall ends under a curved ceiling, from drawings of a real room.
- [x] A check on the mesh of the four rooms' zones: no skull is cut by the band or the ceiling, on level or curved tops; it fails on the old code. The stretch stays within a stated bound.
- [x] The commit message gives the measured cause of each of the four faults.
- [x] `python -m pytest tests/test_wall_bands.py -q` passes with a check on the mesh of the four rooms, which fails on the old code: round each banded wall the band has no gap but where an opening or an accepted cause breaks it, and its picture's scale stays within a stated bound of the rest of the band's at corners.
- [x] A render of a corner and of the ceiling's curve, before and after, seen by the lead.
- [x] Look 487.3 in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md) is rewritten for the fixed band and says where to stand.
- [x] A `Behaviour:` commit that re-records only what it moves and names those builds and why; quick tier ✔; gate and full: lead batch.

## Pitfalls
- Phase 5 holds the file: change only the band's functions, and keep clear of `_surround_doors` ([step 483 task 11](../../S-483-accepted-packs/tasks.md) edits it).
- Other rooms' caps share the code: say which builds move, and look at one that is not an ossuary.
- Record only when the lead says so: other branches record the same goldens.

## Result
✔ bee1e24c · quick ✔ 6183 passed; corpus 47 of 47; gate and full: lead batch · low rooms: 39eb2ab6, quick ✔ 6184 passed; corpus 47 of 47; gate and full: lead batch
