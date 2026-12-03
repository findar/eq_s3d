# Archive — S-147 Timing flake

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The Y7 recipe-texture test reads interleaved CPU time, best of 3, against the same 2 s budget | `6db073d2` |

## Decisions

1. **Timing flake is step 147** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Y7 times in interleaved CPU time** (task 1): placeholder/recipe pairs interleaved, best of three each, in
   `process_time` (the build is single-threaded); the spec is planned once and deep-copied. Beside a quick tier the
   added cost reads 0.70-0.77 s (wall read 0.85-1.32 s, and 2.08 s in a full run); the 2 s budget is unchanged.

## Follow-ups
