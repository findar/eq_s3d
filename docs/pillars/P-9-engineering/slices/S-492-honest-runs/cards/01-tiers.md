# 1 — Clock tests alone, and one command a tier

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-492-Req-1](../requirements.md#s-492-req-1) and [S-492-Req-2](../requirements.md#s-492-req-2): a marker, `timed`, for a test that can fail because the machine is busy, and a script, `scripts/tier.py`, that runs a tier whole: everything else side by side, then its `timed` tests alone, then one line in a log.

## Done when
- [ ] `timed` is in [`pytest.ini`](../../../../../../pytest.ini) with its meaning. It is on every test whose assertion compares a measured time with a limit. Start from these files, which read a clock, and read each: `test_decor_bands`, `test_features_sweep`, `test_graph_layout_build`, `test_material_test_zone`, `test_outdoor_dungeon_build`, `test_room_warm_gives_way`, `test_site_bands`, `test_texture_conformance`, `test_texture_manifest`, `test_vertical_build`, `test_walls_build`, `test_warm_looks`, `test_wilderness_build`, `test_wilderness_trees`; then search for any other (`perf_counter`, `monotonic`, `process_time`, `time.time`, `took_ms`, `timeout`). The commit body lists each test marked and each file read and left alone, with why.
- [ ] Four more places a slow machine shows, each read and settled in the commit body: sweeps that give up on a build after 300 or 600 s (`test_features_sweep`, `test_walls_build`, `test_walls_mixed`, `test_graph_layout_build`, `test_vertical_build`, `test_ruleset_linear`); single builds with a wall-clock limit (`test_features_build`, `test_features_controls`, `test_outdoor_walls`, `test_outline_build`, `test_relief`, `test_walls_controls`, `test_race_sizing`); generous waits (`test_edit_route`, `test_shape_templates`, `test_browser_bridge`); and unpinned builds that stop trying plans at the pipeline's own limit. A limit at least ten times what the work takes alone may stay as it is.
- [ ] `_probe_uncovered` in `tests/pbt_helpers.py` asks for single arrays of up to 1 GB, and `test_outline_completeness` ran out of memory on it in three full runs. It works in blocks of at most about 32 MB, with the same answers on that test's pinned example.
- [ ] A test that checks a time and something else beside it is split in two, so the other half still runs beside the rest.
- [ ] A limit that is wider in a parallel run (`PYTEST_XDIST_WORKER`, in `test_walls_build` and `test_graph_layout_build`) has only its narrow value, now that it runs alone. If it fails alone on this machine, stop and report the number.
- [ ] Hypothesis's limit of 200 ms an example ([`tests/conftest.py`](../../../../../../tests/conftest.py)) holds only in a run with no parallel workers. In a parallel run there is none: `test_outline_completeness` and `test_parser_tolerance` failed on it for no fault.
- [ ] `python scripts/tier.py quick|gate|full` takes the machine's lock itself (through [`scripts/heavy.py`](../../../../../../scripts/heavy.py), not a copy of it), runs the tier's tests without the `timed` ones as today (same workers, same profile), then its `timed` ones with `-n 0`, prints each failure's name and one summary, and exits 1 on any failure. Arguments after `--` go to pytest. Between them the two parts run every test the tier ran before: a test holds this by collecting names (`--collect-only`), and the commit body gives both counts.
- [ ] It adds one JSON line to `tiers.log` beside `heavy.log`: when, branch, commit, how many files were changed or untracked, the tier, passed, failed, skipped, seconds, the failures' names, and `moved`: true when the commit or a tracked file changed while it ran. When it moved, the summary says so and to run it in a worktree of its own.
- [ ] `python scripts/tier.py log` prints the last ten lines, readable; `python scripts/tier.py last full` prints the last full run with no failure and how many commits this branch is past it, and exits 1 when there is none.
- [ ] `tests/test_tier.py`: the pieces that build the commands, read a result and write and read the log, with pytest itself not started, but for the one collecting test. Under 20 s.
- [ ] `python scripts/tier.py quick` passes on your branch; its summary goes in the commit body. Then `python -m pytest tests/ -q -n 0 -m timed` under the lock, alone: every limit's test passes, and the time it takes goes in the commit body.

## Pitfalls
- Change no limit's number and remove no test.
- A test that reads a clock to measure, prints it, and never fails on it is not `timed`.
- `tests/conftest.py` puts the test processes at below-normal priority and takes 80% of the cores: keep both.
- The quick tier on GitHub ([`tests.yml`](../../../../../../.github/workflows/tests.yml)) calls pytest itself; [task 2](02-nightly.md) moves it.
- Don't edit [`AGENTS.md`](../../../../../../AGENTS.md): the close writes the new commands there. The old ones must still work.

## Result
