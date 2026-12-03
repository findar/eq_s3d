# Archive — S-135 Shared builds

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A build log (`EQ_S3D_BUILD_LOG`, `scripts/build_log_report.py`): 360 of 2510 builds repeat, 701 of 7485 build s (2.6 % of worker time), 58 s across files; nothing worth moving | `c31e08a6`, `f6849cc5` |
| 2 | AGENTS.md: a new test reuses a shared build where one fits | `0f0db701` |

## Decisions

1. **Shared builds is step 135** (the user, 2026-12-02: "I am concerned that we generate entirely new resources to test against unnecessarily"). Opened from the user's question; its files are owned by no step in flight.

2. **Repeats are 2.6 % of the run; no build moved** (task 1, full run at `0f0db70`, log on). 2510
   build calls, 2150 distinct, 360 repeats costing 701 of 7485 build seconds (about 27,100 worker
   seconds at 12 workers). Same test 525 s, same file 117 s, across files 58 s. The top repeater,
   `test_properties_pipeline::test_availability_follows_enabled` (261 s, 2 zones x16), repeats
   because Hypothesis seeds the global `random`, so the Server's fresh seed is the same each
   example; sharing it means faking the Server build the test exists to run. Next,
   `test_wilderness_trees::test_dense_trees_add_at_most_3s_at_huge_with_sites` (64 s) times
   repeated builds on purpose. Everything else is under 15 s a key. The wall is set by the
   sweep collector `test_site_bands::test_p9_normal_zones_measure_inside_the_stock_bands`
   (1273-1412 s), not by repeats; full runs varied 1760-2258 s with machine load.
3. **The build log keys a build by every spec field**, as JSON: `ZoneSpec.__repr__` is a summary
   (name and counts), and keying on it read 4452 s of false repeats.

## Follow-ups
- **The full run's long pole is `test_site_bands::test_p9_normal_zones_measure_inside_the_stock_bands`**
  (1273-1412 s of a 1846-2258 s run): the collector claims and builds the sweep's zones serially
  when it starts early. Starting the per-chunk tests first, or splitting the collector, would
  cut the wall more than any repeat can.
