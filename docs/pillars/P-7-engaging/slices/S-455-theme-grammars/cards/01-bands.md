# 1 — The band test, the dry-run measures, the topology words

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-455-Req-2](../requirements.md#s-455-req-2), [S-455-Req-4](../requirements.md#s-455-req-4). Write `tests/test_theme_grammars.py` as the [design](../design.md#the-bands-and-how-they-are-held) says: the dry-run measures per theme (seeds 0-39, 16 and 30 rooms, `grow` then `deep_to_far_end`), the three themes' bands and motif directions (each skipped, its reason naming its task), today's `classic_eq` numbers as the comparison, the check that every dungeon base set carries the big-race rules, the shared `swim` and `hidden` chances and `way_in`, and the built-zone climax check in the gate tier. Teach `scripts/topology_rules.py dry-run` to print the same measures. Make "branching" words name no rule set (`_TOPOLOGY_SETS`), so a theme keeps its own set and the engine's fork pass branches it; count what that moves.

## Done when
- [ ] `python -m pytest tests/test_theme_grammars.py -q`: the `classic_eq` comparison and the shared-rules check pass; each theme's bands skipped.
- [ ] `python scripts/topology_rules.py dry-run classic_eq --graphs 40 --rooms 30` prints loops, dead ends, hubs, depth, route share, Level changes on the route, farthest off the route and the entrance's first hub; `python -m pytest tests/test_topology_rules_script.py -q` green.
- [ ] `python -m pytest tests/test_planner.py -q` green with "branching" naming no set; the builds it moves (branching prompts on the `warren` and `cave` themes) named in the commit; `python scripts/record_rooms.py --check` unchanged.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The dry-run grows without the layout, so it reads the rules alone; the built-zone check is the second guard. Keep the dry-run test graph-only (no spec, no build) so it stays in the quick tier.
- [`tests/test_ruleset_warren.py`](../../../../../../tests/test_ruleset_warren.py) is the model of a set's band test.

## Result
✔ ca716392 · quick 6021 passed (2 known P-5-398 failures); gate and full: lead batch 5fc2030a ✔ (only the known P-5-398 failures)
