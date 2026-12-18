# 2 — The tomb grammar

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1) to [S-455-Req-3](../requirements.md#s-455-req-3). Write `rules/topology/tomb.toml` as the [design](../design.md#tomb-a-long-descending-trunk-with-dead-end-crypts) says (a trunk stage, a crypts stage, no loops stage, short crypts so the trunk's end stays the deepest room), point the `tomb` row of `themes.toml` at it, add it to the treasury layer's `fits`, and tune the weights until the tomb's bands pass. Unskip the tomb's bands. Re-measure the tomb's step 454 rows with `scripts/rule_feature_survey.py`.

## Done when
- [ ] `python scripts/topology_rules.py check` clean; `python -m pytest tests/test_theme_grammars.py tests/test_graph_tags.py -q`: the tomb's bands and directions pass; its swim, hidden and `way_in` rows re-measured, before and after in the commit (water columns per stair held at the same chances).
- [ ] `python scripts/heavy.py run -- python -m scripts.sweep_themed_navigability --only tomb --layouts graph --verticality flat moderate dramatic --rooms 8 16 30 --seeds 10 --pin-seeds --jobs 8`, and the same with `--outdoor`: every build passes its gate.
- [ ] The climax at the deep end and quality in band over seeds 1-40 (the gate-tier test); gating solvable.
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded (`tomb_froglok`, `outdoor_tomb_goblin`), what moved named in the commit; `python scripts/record_worlds.py --check` clean or re-recorded with the cause; open looks on a tomb seed re-pointed and named.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- A crypt deeper than the trunk's end pulls the climax into it (`layout_engine.deep_to_far_end` swaps the deep room with the farthest). Keep crypts short; `deepen` stays out of the finish stage.
- Loops are rings of four or five, never three (`classic_eq.toml`'s header). The quality gate asks one loop from 23 rooms.
- Copy the shared rules as they are (big-race rules, chances, `way_in`); the shared-rules check holds them.

## Result
✔ debb8774 · quick 6034 passed (the two known P-5-398 failures); gate and full: lead batch 5fc2030a ✔ (only the known P-5-398 failures)
