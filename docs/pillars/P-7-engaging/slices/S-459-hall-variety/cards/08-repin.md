# 8 — Re-pin the cases the halls moved

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-459-Req-3](../requirements.md#s-459-req-3). Task 1's shorter halls lay the themed zones out anew, and slow tests that pin a themed zone lost their case (all green at S-458's batch, all failing since task 1). Once tasks 6 and 7 have landed (both move layouts again), re-pin each one to the first seed upward from the old one that still has the case, or re-record it with its own script, with a line in the test's seed history. Nothing loosened.

- `tests/test_room_context.py::test_the_corpus_still_matches_the_room_stage` (fortress_goblin_built, warren_kobold_rough, temple_human_hewn): re-record with `scripts/record_rooms.py`.
- `tests/test_room_context.py::test_a_corridor_under_a_room_on_another_level_keeps_its_floor`: no room stands over its corridor any more.
- `tests/test_resize.py::test_nothing_outside_the_affected_set_moves[tomb_s4]`: room_0 refuses two widens now; say why in the history and keep the case if the refusals are real.
- `tests/test_district_shapes.py::test_the_cut_keeps_the_loops_it_can_in_its_shape[tomb-16-factional]`: seed 30's cut reports no notes but doesn't hold the wings shape (thresholds `[(4, 3)]`). Find out whether that's a fault in the cut (`generators/districts.py`); if it is, fix it there rather than re-pinning.

Task 7's placement moved these quick-tier cases too (each passes at its parent):

- `tests/test_junctions.py::test_crossing_links_build_a_junction` and `::test_junction_walks_every_arm` (goblin seed 2237).
- `tests/test_covered_floors.py::test_a_sill_opens_no_edge`.
- `tests/test_graph_drops.py::test_a_zone_with_no_tag_builds_as_before`, the fortress and warren hashes.
- `tests/test_graph_tags.py::test_a_hidden_wall_stands_only_on_a_hidden_edge`.
- `tests/test_pillar_height.py::test_goblin_warren_room_7_stands_taller`.

## Done when
- [x] `python -m pytest tests/test_room_context.py tests/test_resize.py tests/test_district_shapes.py tests/test_junctions.py tests/test_covered_floors.py tests/test_graph_drops.py tests/test_graph_tags.py tests/test_pillar_height.py -q` green but for the other session's known failures (graph_drops' no-tag delve and tomb).
- [x] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md), "A layout change moves every open look's rooms".

## Result
✔ 85bb934c · named run 362 passed (delve and tomb hashes: the other session's) · quick ✔ 6135 passed; gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
