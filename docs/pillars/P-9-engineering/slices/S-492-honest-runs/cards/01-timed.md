# 1 — Tests that read a clock have a mark

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-492-Req-1](../requirements.md#s-492-req-1): a marker, `timed`, on every test that can fail because the machine is busy, so that a tier can run those alone ([task 6](06-tier.md)); and three other things that fail on a busy machine for no fault, put right.

## Done when
- [x] `timed` is in [`pytest.ini`](../../../../../../pytest.ini) with its meaning. It is on every test whose assertion compares a measured time with a limit. Start from these files, which read a clock, and read each: `test_decor_bands`, `test_features_sweep`, `test_graph_layout_build`, `test_material_test_zone`, `test_outdoor_dungeon_build`, `test_room_warm_gives_way`, `test_site_bands`, `test_texture_conformance`, `test_texture_manifest`, `test_vertical_build`, `test_walls_build`, `test_warm_looks`, `test_wilderness_build`, `test_wilderness_trees`; then search for any other (`perf_counter`, `monotonic`, `process_time`, `time.time`, `took_ms`, `timeout`). The commit body lists each test marked and each file read and left alone, with why.
- [x] Four more places a slow machine shows, each read and settled in the commit body: sweeps that give up on a build after 300 or 600 s (`test_features_sweep`, `test_walls_build`, `test_walls_mixed`, `test_graph_layout_build`, `test_vertical_build`, `test_ruleset_linear`); single builds with a wall-clock limit (`test_features_build`, `test_features_controls`, `test_outdoor_walls`, `test_outline_build`, `test_relief`, `test_walls_controls`, `test_race_sizing`); generous waits (`test_edit_route`, `test_shape_templates`, `test_browser_bridge`); and unpinned builds that stop trying plans at the pipeline's own limit. A limit at least ten times what the work takes alone may stay as it is.
- [x] A test that checks a time and something else beside it is split in two, so the other half still runs beside the rest.
- [x] A limit that is wider in a parallel run (`PYTEST_XDIST_WORKER`: `test_walls_build`, `test_graph_layout_build`, `test_decor_bands`, `test_features_sweep`, `test_site_bands`) has only its narrow value, now that it runs alone. If it fails alone on this machine, stop and report the number.
- [x] Hypothesis's limit of 200 ms an example ([`tests/conftest.py`](../../../../../../tests/conftest.py)) holds only in a run with no parallel workers. In a parallel run there is none: `test_parser_tolerance` failed on it for no fault (545 ms in a full run). Its "too slow" health check goes the same way: `test_repeat_and_json_round_trip_measure_the_same` (`tests/test_quality.py`), which takes 1.2 s alone, failed on it on 2026-12-25 with the machine busy.
- [x] `floor_boundary_samples` and `_probe_uncovered` in `tests/pbt_helpers.py` make their sample points and probes for every edge at once (single arrays of up to 1 GB), and `test_outline_completeness` ran out of memory on them in three full runs. Both work over blocks of edges or points, so that no array they make for the work is over about 32 MB (the returned arrays aside), with the same answers on that test's pinned example. The commit body gives the peak memory before and after.
- [x] Nothing is lost: `python -m pytest tests/ -q -n 0 --collect-only` counts the same tests as before, plus one for each test you split. The commit body gives both counts.
- [x] Under the lock, alone: `python scripts/heavy.py run -- python -m pytest tests/ -q -n 0 -m timed`. Every limit's test passes, and the time it takes goes in the commit body.
- [x] Quick tier, without them: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate and not timed" --hypothesis-profile quick`.

## Pitfalls
- Change no limit's number and remove no test.
- A test that reads a clock to measure, prints it, and never fails on it is not `timed`.
- `timed` goes beside `slow` or `gate`, never in place of it: each test stays in its tier.
- `tests/conftest.py` puts the test processes at below-normal priority and takes 80% of the cores: keep both.
- A `timed` test run beside others may now fail, since its wide limit is gone. That is expected until every caller uses [task 6](06-tier.md)'s command; say so in the commit body.
- Collecting the whole suite takes about 85 s.
- `test_y7_recipe_textures_add_at_most_2s` takes a build with plain textures away from one with painted ones. Since the laid pillars read their wall's joints from its picture (S-497/19), the plain build paints 34 pictures too, so the difference fell from 1.9 to 0.8 s with nothing faster. Measure the painted build's own time instead, or the drawing alone.

## Result
✔ d5f31f2d, 956464ed · timed 16 passed; quick ✔ 7114 passed; gate and full: lead batch
