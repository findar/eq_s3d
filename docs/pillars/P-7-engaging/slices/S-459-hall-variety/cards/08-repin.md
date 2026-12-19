# 8 — Re-pin the cases the halls moved

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-459-Req-3](../requirements.md#s-459-req-3). Task 1's shorter halls lay the themed zones out anew, and slow tests that pin a themed zone lost their case (all green at S-458's batch, all failing since task 1). Once tasks 6 and 7 have landed (both move layouts again), re-pin each one to the first seed upward from the old one that still has the case, or re-record it with its own script, with a line in the test's seed history. Nothing loosened.

- `tests/test_room_context.py::test_the_corpus_still_matches_the_room_stage` (fortress_goblin_built, warren_kobold_rough, temple_human_hewn): re-record with `scripts/record_rooms.py`.
- `tests/test_room_context.py::test_a_corridor_under_a_room_on_another_level_keeps_its_floor`: no room stands over its corridor any more.
- `tests/test_resize.py::test_nothing_outside_the_affected_set_moves[tomb_s4]`: room_0 refuses two widens now; say why in the history and keep the case if the refusals are real.
- `tests/test_district_shapes.py::test_the_cut_keeps_the_loops_it_can_in_its_shape[tomb-16-factional]`: seed 30's cut reports no notes but doesn't hold the wings shape (thresholds `[(4, 3)]`). Find out whether that's a fault in the cut (`generators/districts.py`); if it is, fix it there rather than re-pinning.

## Done when
- [ ] `python -m pytest tests/test_room_context.py tests/test_resize.py tests/test_district_shapes.py -q` green.
- [ ] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md), "A layout change moves every open look's rooms".

## Result
