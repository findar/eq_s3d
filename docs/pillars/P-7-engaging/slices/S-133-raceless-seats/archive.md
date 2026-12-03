# Archive — S-133 Race-less seats

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Race-less seats is step 133** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

## Follow-ups

- Task 1 (`c01df99c`) is not landable until two gate regressions are fixed (both pass on master, fail on the
  branch at one attempt; root causes outside task 1's Owns):
  - race-less graph dramatic 16 seed 2018, corr_17: a stair breach rising 108 u over ~133 u (riser 3.9 u, tread
    1.43 u, headroom 5.1 u), the signature of [P-2-46](../../../P-2-traversable/OPEN.md#p-2-46)'s graph moderate 24
    seed 2035 corr_27; recheck after step 130.
  - race-less graph dramatic 24 seed 2010, corr_12 (the 1-2 Threshold, rough 0.12): open seam at (281.6, -121.1).
    The seam's Transition point is rounded to 3 decimals and lies 0.003 u off a path vertex, so
    `routing.split_path` cuts a 0.003 u stub leg (`generators/routing.py`, `generators/geometry.py`).
- 31 pairs lose their breach to a race-less seat (120 gain one): a seat counts host rooms in reach before
  elevation, so some land where the floor-height cap (`_edge_cap`) or the later crossing passes refuse the
  breach (classic dramatic 12 seed 2014: 3 of 5 in-reach pairs refused on height). Raced seats share this.
