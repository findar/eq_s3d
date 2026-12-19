# 4 — Whole one-way Districts

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-457-Req-4](../requirements.md#s-457-req-4). With task 3's rule, an intrusion pair whose every link would drop no longer needs a return: lay one where `_add_return` finds one, else keep the drops ([design](../design.md#whole-one-way-districts)). An `abandoned_vs_active` zone's Threshold into an abandoned District may drop (never a gated one). Measure over seeds 0-39 (graph and classic, 16 and 30 rooms, intrusion): intruders entered one way as a whole, and with a return, before and after (in the commit). Tests: an intruder drawn one-way whole passes the gate; gating stays solvable.

## Done when
- [x] `python -m pytest tests/test_drops.py tests/test_graph_drops.py tests/test_district_shapes.py tests/test_district_gate.py -q` green.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser as task 2.

## Result
✔ 0b224d4b · 216 passed; quick ✔ 6084 passed; gate b079b678 ✔; full 7e57dead ✔ (fixes in agent/s457fix; the 45 left are the doorway-frames and wing-layers commits')
