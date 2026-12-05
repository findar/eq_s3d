# Archive — S-228 Corr 5 seam

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Corr 5 seam is step 228** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The seam was float drift, not the frame** (task 1, `65744cea`): seed 2003's corr_5 is a ramp split at its frame
   (x 99.605); the rough part's last section ended at a + run * n / n = 99.60500000000002, the straight part began at
   99.605, either side of the gate's 0.01 u edge key. `_add_rough_leg` and `_add_ramp_corridor` now end their last
   section on the end itself. `_add_stepped_corridor` keeps its lerp: a stair is never split at a Seam.

## Follow-ups

- Seed 2016 (giant fortress, kobold warren, graph, 16 rooms, moderate and dramatic) fails the gate on `corr_0: gap`, a
  dug pit ramp (rise 88.9 u); master fails it the same way. Not in step 218's sweep result (219 of 220 passed then).
