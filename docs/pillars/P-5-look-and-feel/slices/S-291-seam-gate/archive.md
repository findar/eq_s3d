# Archive — S-291 Seam gate

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `analyzer/floor_seams.py` (moved from the test; results unchanged: door 61, cover 17, off 0 over step 284's builds); the slope check judged per face pair, so it can fire; a real ramp seam (fortress + cave, seed 3002) pinned on its slope break | `c380d13c`, `ba058ae6` |

## Decisions

1. **Seam gate is step 291** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The seam check is `analyzer/floor_seams.py`** (task 1, `c380d13c`): `floor_seams(spec, mb)` returns `FloorSeam`
   (kind, cells, middle, materials, sloped); `tests/test_covered_floors.py` imports it. Step 284's 40 builds give the same
   seams (door 61, cover 17).
3. **A slope break is judged per pair, not per cell** (task 1): a cell held both sides' faces only inside the seam, never
   on its edge (a straight 15-degree seam: 20 of 60 cells), so no seam could class `slope`. The fix only touches runs
   that were neither cover nor door, so no class moved.
4. **A real build's slope breaks lie on door lines** (task 1): a ramp starts at its door's wall plane (step 256), so the
   seam it makes classes `door` (checked first). Pinned on fortress (giant) + cave, intrusion, 20 rooms, moderate, seed
   3002: the `cave_floor`/`fortress_floor` seam is on the break in all 59 cells. 96 hunted builds: no `slope`, no `off`.

## Follow-ups

- **No real build makes a `slope` seam:** every slope break met (96 builds, four plans, four relationships, two
  verticalities) lies on a door line. The class is pinned only on a hand-made seam; a builder change that sets a slope
  break off a door (a natural ramp starting inside a room) would be its first real case.
- **No sweep reports the seam classes yet:** `floor_seams` is reusable now, but the walk gate and the sweeps don't call it.
- Not looked at in 3D: the pinned ramp seam (seed 3002, near (127, 971, -13)).
