# Archive — S-133 Race-less seats

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Race-less intruders seated on the same hall bound as raced ones: pairs with no breach 242 to 153 of 2354, 1440 of 1440 sweep zones pass the gate; a path cut a sliver off a straight vertex is cut at the vertex | `c01df99c`, `768cbbb4` |

## Decisions

1. **Race-less seats is step 133** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A race-less intruder is seated as a raced one is** (task 1, `c01df99c`): `_apply_district_races` returns before
   marking a seat with no District race, so the call in `_generate_once` also seats a race-less intrusion (no
   envelope), after the room types, on the same `_breach_bound`. Pairs with no breach 242 -> 153 of 2354 at master
   `12ebdf8e` (race-less 170 -> 81, raced 72 unchanged); 403 race-less builds change.
3. **A path cut a sliver off a straight vertex is cut at the vertex** (task 1, `768cbbb4`; Owns widened by the lead to
   `routing.split_path`). A seam drawn 0.0026 u short of a run-out's end (which `hold_route` keeps) left a sliver leg,
   an open seam at the 0.01 u the gate keys edges at (race-less graph dramatic 24 seed 2010). Not rounding: the
   unrounded point is as far off. Within `SPLIT_SLIVER` (0.05 u, the gate's `OUTLINE_TOL`) of a vertex the line runs
   straight through, the cut is at the vertex.

## Follow-ups

- 31 pairs lose their breach to a race-less seat (120 gain one): a seat counts host rooms in reach before
  elevation, so some land where the floor-height cap (`_edge_cap`) or the later crossing passes refuse the
  breach (classic dramatic 12 seed 2014: 3 of 5 in-reach pairs refused on height). Raced seats share this.
