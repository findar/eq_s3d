# 6 — A climax never stands lower than a plain room of its size

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-459-Req-3](../requirements.md#s-459-req-3). Since task 2, lizardman seed 25 (12 rooms, moderate) builds its climax, room_10, as a huge 156 u chamber with a 32.4 u ceiling (45.8 u under its pillar lift), while room_9, a plain huge room beside it, stands 54 u. The climax reads lower than a side room. Adjoining only moved the seed so that a plain huge peer exists; the low draw is the climax's own. Find why a climax's plain height can fall that far under its Size_Class (its type's ceiling, the band position drawn, or a cap) and fix that cause, so `test_pillar_height::test_every_pillared_room_is_taller_than_its_plain_peers` passes as written.

## Done when
- [x] `python -m pytest tests/test_pillar_height.py -q` green, with no assertion loosened and no seed moved.
- [x] Over seeds 1-40 of the test's 14 plans, no climax's plain height under the median plain room of its race and Size_Class (commit body: before and after counts).
- [x] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). A climax's ceiling is held under any slab over it (`semantics._above_limit`): a cap that holds one low is a layout matter, not a height draw.

## Result
✔ 498376ea · quick ✔ 6135 passed; gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
