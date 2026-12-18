# 2 — The relationship shapes the cut

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-456-Req-2](../requirements.md#s-456-req-2). Pass the relationship into `partition_districts` (the layout's call and `climax_groups`) and place the cuts by it ([design](../design.md#the-relationship-shapes-the-cut)): sequential in a chain, factional off a hub in District 0, intrusion as today. A relationship whose shape no cut meets at the size floor falls back to the free pick with a build note. Add to `tests/test_district_shapes.py`: the shape holds where a cut meets it (a chain; every factional cut's parent in District 0, a hub among them), and sequential and factional draw different graphs in most seeds (the count in the commit).

## Done when
- [ ] `python -m pytest tests/test_district_shapes.py tests/test_districts.py tests/test_district_boss.py tests/test_district_gate.py -q` green.
- [ ] Task 1's loop checks still pass for every relationship.
- [ ] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser as task 1.
- The classic layout calls `partition_districts` too; keep its builds walkable (`tests/test_district_gate.py`).

## Result
✔ c6aae887 · quick ✔ 6060 passed; gate and full: lead batch 762d7aa8 ✔ (only the known P-5-398 failures)
