# Archive — S-353 Label speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The Map's label searches run by row and nearest first: District label search raced 2001-2010 33.1 to 0.7 s (2003 6.83 to 0.10 s), 50 Maps byte-identical | `12f7777d` |

## Decisions

1. **Label speed is step 353** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The label searches stay exact, only faster** (task 1): the region test runs a row at a time (scanline), distance only off the region, room labels nearest first in chunks; all 50 captured Maps render byte-identical, so no golden moved.
3. **Step 346 slowed no stage but the label search** (task 1): pre-entryway builds (`44ee5ed3`) already paid it (raced 38.7 s); the sweep totals swing 1.5x with machine load, so stage times compare within one run.

## Follow-ups

1. Plan (`plan_to_spec`) is the biggest stage left: raced seeds 2001, 2002 and 2005 spend 11-47 s in it, before step 346 and after (task 1's profile); worth its own profile.
