# 3 — The mine delve grammar

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1) to [S-455-Req-3](../requirements.md#s-455-req-3). Write `rules/topology/delve.toml` as the [design](../design.md#mine-delve-shafts-going-down-with-branching-galleries) says (a shafts stage going down, galleries of two or three rooms on their landing's Level, a side shaft, a flooded sump, one low-weight cross-cut), point the `mine_delve` row of `themes.toml` at it, add it to the workings and drowned layers' `fits`, and tune until the mine delve's bands pass and it differs from the tomb as the design says. Unskip its bands. Re-measure its step 454 rows.

## Done when
- [ ] `python scripts/topology_rules.py check` clean; `python -m pytest tests/test_theme_grammars.py tests/test_graph_tags.py -q`: the mine delve's bands and directions pass (more Level changes on the route and longer side branches than the tomb's); its swim, hidden and `way_in` rows re-measured, before and after in the commit.
- [ ] `python scripts/heavy.py run -- python -m scripts.sweep_themed_navigability --only mine_delve --layouts graph --verticality flat moderate dramatic --rooms 8 16 30 --seeds 10 --pin-seeds --jobs 8`: every build passes the gate.
- [ ] The climax at the deep end and quality in band over seeds 1-40 (the gate-tier test; today 16 rooms seeds 6 and 18 sit two links short: say what they do now); gating solvable.
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded (`mine_delve_ogre_rough`, the `mine_delve_rock` cut), what moved named in the commit; `python scripts/record_worlds.py --check` clean or re-recorded with the cause; open looks on a mine delve seed re-pointed and named.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- Shafts put more Levels on the route: ramps subdivided and elevation bounded by the corridor run ([LESSONS](../../../../../LESSONS.md), "Geometry / fields"). At `dramatic` the vertical rules double: check the gate there before tuning `moderate`.
- A sump's `swim` stays off the way (step 454: the grow refuses a swim that is the only way on).

## Result
✔ 61aac5af · quick 6047 passed (the two known P-5-398 failures); gate and full: lead batch 5fc2030a ✔ (only the known P-5-398 failures)
