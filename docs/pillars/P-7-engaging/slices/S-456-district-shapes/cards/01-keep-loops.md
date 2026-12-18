# 1 — The cut that keeps loops, and its test

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-456-Req-1](../requirements.md#s-456-req-1). Score `partition_districts`' cuts by the links they drop first, then by size as today ([design](../design.md#the-cut-that-keeps-loops)). Write `tests/test_district_shapes.py`: spec-only builds (graph layout, moderate, no theme, `tomb`, `fortress`; seeds 0-39; 16 and 30 rooms), each with Districts against the same zone without; a zone whose loop some cut meeting the size floor could spare must keep a loop, and loops a zone with Districts at least 0.85 of those without, per theme and size. Write the requirements' table again from the new numbers in the commit body.

## Done when
- [ ] `python -m pytest tests/test_district_shapes.py tests/test_districts.py -q` green.
- [ ] A zone without Districts unchanged: `python scripts/record_rooms.py --check` moves only Districts fixtures (named in the commit).
- [ ] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks, no seed swaps without proof, root causes.
- The rng: draw the tie-break as today (one `rng.random()` per candidate, in the same order), so a cut that wins on dropped links doesn't shift other draws more than it must.
- `climax_groups` re-runs the cut on a copy of the rng; it must still match the layout's (a test in [`tests/test_district_boss.py`](../../../../../../tests/test_district_boss.py) or nearby holds that).

## Result
✔ a13574fe · quick ✔ 6060 passed; gate and full: lead batch 762d7aa8 ✔ (only the known P-5-398 failures)
