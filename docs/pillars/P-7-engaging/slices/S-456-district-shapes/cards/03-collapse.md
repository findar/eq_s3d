# 3 — An abandoned District collapses

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-456-Req-2](../requirements.md#s-456-req-2). Under `abandoned_vs_active`, after the cut, drop about half the loop-closing links inside each abandoned District, drawn from a generator salted off the rng (as `condition_rng` does) so nothing earlier moves, and record them in the sidecar as collapsed passages ([design](../design.md#the-relationship-shapes-the-cut)). Never drop a link the walk needs: every room stays reachable, each District's climax stays its deepest room. Add to `tests/test_district_shapes.py`: an abandoned District has fewer loops and a higher dead-end share than the same zone drawn sequential, over seeds 0-39 (the numbers in the commit), and all three relationships draw different graphs in most seeds.

## Done when
- [x] `python -m pytest tests/test_district_shapes.py tests/test_district_gate.py tests/test_district_purposes.py -q` green.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser as task 1.
- Collapsing happens before pacing, so the climaxes are read on the collapsed graph.

## Result
✔ f7810581, eb9e7dfa · 141 passed; quick ✔ 6061 passed; gate and full: lead batch 762d7aa8 ✔ (only the known P-5-398 failures)
