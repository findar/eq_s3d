# Archive — S-144 Shaft test split

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The shaft sweep is 8 spread pieces and a summary: the test 576.7 s to its longest piece 177.7 s, full run 1912 to 1805 s | `5fc67bdb` |

## Decisions

1. **Shaft test split is step 144** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The shaft sweep is 8 spread pieces and a summary** (task 1). One piece per zone type, room
   count and lock count (seeds 1-20 each, every assertion kept), marked `spread`; each computes
   its sweep on `shared_results`. The whole-sweep `seen >= 10` is
   `test_some_sweep_layouts_have_shafts`, which reads the pieces (or builds what none made). Full
   run alone: the test 576.7 s → longest piece 177.7 s; wall 1912 → 1805 s; 5844 → 5852 collected.

## Follow-ups
- **`test_texture_conformance::test_y7_recipe_textures_add_at_most_2s` flaked under full load** (task 1):
  2.08 s added vs its 2 s budget in the before run at 7950b30d; it passed in the after run. A
  wall-clock budget measured while 11 other workers build.
- **Run alone, the shaft file's summary can build pieces serially** (task 1): `pytest
  tests/test_shafts.py -n auto` (21 tests) handed the summary to an idle worker early, and it took
  274.6 s. In the full run it was under 101 s. Only matters for file-alone runs.
