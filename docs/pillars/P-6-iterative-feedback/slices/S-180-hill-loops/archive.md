# Archive — S-180 Hill loops

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Where a replan adds no loop under a hill, `_join_loop` cuts a level hall, a ramp or a stair between the nearest two unjoined rooms inside the hill: refusals on 5 and 8 rooms, seeds 1-6, 5 to 0; every edited zone passes the gate | `74ee8b24` |

## Decisions

1. **Hill loops is step 180** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A hill no replan loops gets a stair cut between two rooms as they stand (task 1).** `_set_topology` still replans first; under a hill, when the replan adds no loop, `_join_loop` cuts a hall between the nearest pair not yet joined: a level hall or a ramp (grade 0.5) on the facing walls, else a stair (`steps` AUTO_STAIRS, facing walls or a U, as `LayoutGenerator._stair_candidates`) that `geometry.stair_layout` folds, kept clear in plan, inside the Envelope, off the Tunnel and Apron, and never round a lock. Ramps can't serve the refused seeds (93-111u climbs over at most 101u runs). The edit is a spec edit (`how` full, no plan fields), so the request keeps its topology. On master 5 rooms seeds 2, 4, 5, 6 and 8 rooms seed 3 refused; now none of the 12 do, each passing the gate.

## Follow-ups

1. A loop joined under a hill isn't replayed by a later replan (a `rooms_seed` rebuild, "flatter"): `set_topology` takes no parameter naming the pair, and `ai/edits.py` (outside this task's Owns) would need one (a `join` pair) for `REPLAYED` to carry it.
