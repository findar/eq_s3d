# Archive — S-96 Cheaper trees

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Grove spacing, tree triangles and the GLB tree node cheaper with identical placements and verdicts (41/41): dense trees add 1.66 to 1.25 s alone; the tree timing tests take the median of five alternating none/dense CPU-time pairs (the user's call), 10 of 10 beside a quick tier | `582c74e7`, `88114e1f`, `5a69d9c2` |

## Decisions

1. **Cheaper trees is step 96** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The GLB writer's tree node is `generators/builder.py` `_vegetation_meshes`** (task 1, named in `582c74e7`):
   the only part of the GLB writer task 1 owns. `core/eqg.py` `write_glb` is not, so trimesh's array hashing
   on export (~0.1 s of the tree node's ~0.25 s) stays.
3. **Same floats, not near floats** (task 1): every change gives identical placements, Footprint rasters, verdicts
   and GLB arrays. Python's `x ** 2` (C `pow`) and `x * x` differ in the last bit for about 1 float in 500, so the
   grove spacing re-judges a centre within 1e-9 of the bound in Python; the stacked `matmul`s give the same 3 x 3
   products as one at a time (checked bitwise); the Footprint clip is skipped only for pairs whose mid-band slice
   lies within the radius less 1e-6 u, which the clip always calls a hit. Old vs new over seeds 1-20 (dense and
   normal) plus seed 31 huge dense: 41 of 41 identical, 70622 trees.
4. **The cost fell 25%, but the timing test is not steadied** (task 1): seed 31 huge with Sites, dense minus none,
   alone: 1.66 to 1.25 s (median of five interleaved pairs). Beside a quick tier the test passed 9 of 10. The test's
   own measure (two none builds, then two dense) gave -0.19 to 5.08 s over ten runs beside a quick tier, on the
   same code: the load changes between its none and dense builds. Interleaved pairs on CPU time gave a median
   1.30 to 2.66 s, since the quick tier slows every CPU-second by about 40%. No exact cut left in task 1's files
   brings either under 3 s with headroom. Not ticked.

5. **The tree timing tests take the median of five alternating none/dense CPU-time pairs** (the user, 2026-12-01: "Alternate, CPU time"; P-9-35). Under a quick tier the huge median ran 1.84-2.55 s, 10 of 10 under the 3 s budget.

## Follow-ups

- The huge-trees 3 s timing (P-9-35) flaked beside a quick tier (task 1: 9 of 10); settled by Decision 5. Its measure takes two
  none builds and then two dense, so load drift between them swings the difference by about ±3 s, on top of a
  cost that is 1.25 s alone but about 2.5 CPU s under a quick tier. Choices for the user: interleave none and
  dense builds and compare CPU time (median 1.3-2.7 s beside a quick tier), run the test alone (outside the full
  parallel run), or set the budget.
- What's left of the trees' cost at huge dense, alone: `check_footprints` about 0.55 s (mostly `coverage`'s
  clips, including the second pass's mostly-missing clips), placement about 0.3 s (the dart throwing, one rng
  draw at a time), the GLB tree node about 0.25 s (trimesh's export, in `core/eqg.py`).
