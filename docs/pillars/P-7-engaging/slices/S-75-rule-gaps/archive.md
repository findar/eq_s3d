# Archive — S-75 Rule gaps

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The placement crash was already fixed by step 66 (`931a79a`); its pinned seeds pass again | `931a79a` |
| 2 | `rules/topology/linear.toml` grows a line of rooms (longest path 0.89-1.0 of rooms, no loops over 3120 graphs; 48 of 48 builds through the gate); the linear prompt words plan it | `eda72190` |
| 3 | `draw-sites` already drew `instead`'s stand-in since step 57 (`6051582`) | `6051582` |

## Decisions

1. **Rule gaps is step 75** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Tasks 1 and 3 were already done on master.** P-7-53's crash was fixed by S-66 task 1 (`931a79a`, the retry keeps a raised try's -inf gap unfloored; `test_dragon_30_crash_seeds_build_and_pass_the_gate` pins 15 and 17, re-run green here), and P-7-51 by S-57 task 2 (`6051582`, `draw-sites` makes placement's `instead` draw; `test_topology_rules_script.py`'s stand-in test, re-run green). Only the trackers lagged: the close marks both fixed with those commits.
3. **A set named after a topology word is read as the word** (task 2, widening its Owns past `_TOPOLOGY_SETS` to `match_rule_set`): a set's own name wins over a topology, so "linear" as a set name made "a linear maze" plan linear, not looped. `match_rule_set` now skips a name that is a topology word, as it skips a Purpose word.
4. **The linear band is the request's own** (no stock zone was surveyed as linear): every grown graph's longest path at least 0.8 of its rooms, no loops, over seeds 1-40 x 5-30 rooms at each Verticality.

## Follow-ups

1. `docs/TOPOLOGY_RULES.md` ("Files") and `rules/topology/README.md` list the shipped base sets without `linear.toml` (outside this slice's Owns).
2. Linear builds (dungeon seeds 1-40, outdoor seeds 1-8) were gated, not looked at in 3D: a 30-room line's spring layout may snake or fold.
