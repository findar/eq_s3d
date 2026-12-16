# 10 — A resize moves an unrelated corridor's ceiling

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal

Found by task 7a: `tests/test_resize.py::test_nothing_outside_the_affected_set_moves[graph16_s2]` (slow) fails on step 432's layouts. Narrowing room_2 by 25% in graph16 seed 2 moves 24 of corr_3's 88 ceiling triangles along y (a ceiling dip from y 211.4, z -64.0 to y 208.4, z -65.1), though corr_3 (room_11 to room_10) is outside the Affected_Set and its spec is unchanged. Something in how a corridor's ceiling is laid reads other rooms or corridors (a seed, an rng draw order, a shared list). Find it and make a corridor's ceiling depend only on its own spec, so an edit can't move it.

## Done when
- [ ] `test_nothing_outside_the_affected_set_moves` passes for every case (re-record graph16_s2's refused-resize list only if the fix changes it, saying why); a regression naming the cause; quick tier no worse than the branch head; walk 200/200 on seeds 1-20 under `scripts/heavy.py`.

## Pitfalls
- [`docs/LESSONS.md`](../../../../../LESSONS.md). Edits must not move what they don't touch (P-6).

## Result

✔ df079c78 · quick ✔ 5748 passed; walk and quality 200/200 (seeds 1-20); gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
