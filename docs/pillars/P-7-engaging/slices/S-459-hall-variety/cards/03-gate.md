# 3 — Gate and bands

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-459-Req-3](../requirements.md#s-459-req-3). Rerun `scripts/quality_sweep.py` under the heavy-run lock for the graph dungeon keys at 16 and 30 rooms with the changed themes, and recalibrate on step 19's rule only a band that now fails more than it allows ([design](../design.md#gate-and-bands)).

## Done when
- [ ] Expected Draws per generate no worse than before for any key (commit body: before and after).
- [ ] `python -m pytest tests/test_quality.py -q` green; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Don't loosen a band to hide a real layout fault: a new failure that clusters on one theme is a bug in task 1 or 2.

## Result
✔ 2c3ae499 · E[draws] no key worse (graph 1.039/1.015/1.031 -> 1.034/1.013/1.026); test_edge_fidelity_over_the_sweep green (temple 0.9741); quick ✔ 6147 passed (the 14 failing are the known ones); gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
