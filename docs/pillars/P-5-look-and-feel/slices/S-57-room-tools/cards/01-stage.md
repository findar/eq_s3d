# 1 — A room staged as built

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-57-Req-1](../requirements.md#s-57-req-1). `decor_stage` and `decor_room.py` take the room's District (its decor
layers), its per-room decor seed and the build's cut drops; the room view route takes them per room; the room view
shows the room's Sites.

## Done when
- [ ] A test stages rooms from built zones (a districted one among them) and gets the build's Props, by model and
      position, for each.
- [ ] The room view of a room with a Site shows it; quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 0bfc287 · quick 3498 passed, full 4816 passed 11 skipped; test_room_tools 9 passed; not looked at in 3D
