# 9 — Walk faults the new layouts reach

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal

Tasks 1 and 2 move layouts so that three seeds in the 21-80 walk sweep reach geometry faults master's layouts never did: goblin 67 room_1 (an open seam), gnoll 44 room_10 (a wall across a throat), temple 34 room_9 (no walkable path from its core to a throat). They are geometry bugs, not layout ones: fix each at its root cause.

## Done when
- [x] Walk 720/720 on seeds 21-80 and 200/200 with quality on seeds 1-20 under `scripts/heavy.py`; each of the three seeds a regression test (`-n 0`) naming the fault; quick tier no worse than the branch head.

## Pitfalls
- [`docs/LESSONS.md`](../../../../../LESSONS.md), "Geometry / fields". Prefer a root cause over loosening the gate.

## Result
✔ f5b75000 · walk 720/720 (21-80), walk+quality 200/200 (1-20); quick 5639 passed, 78 failing, all failing on 88b1f775 too; gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
