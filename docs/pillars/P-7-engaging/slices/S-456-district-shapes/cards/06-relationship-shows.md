# 6 — The relationship shows on the map

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-456-Req-2](../requirements.md#s-456-req-2). The relationship moves only where the cut falls on a graph that is already drawn and placed, so the three plans barely differ. Over seeds 0-11 at 30 rooms, no theme, factional differs from sequential by 1.1 links on average and abandoned by 1.8, out of about 32; at seeds 3 and 4 all three draw the same links. On the map check of 456.1 and 456.2, the three maps at seeds 1 and 2 read as nearly the same plan (two links apart). The look asks whether a player can tell them apart, and on these numbers they can't.

Make each relationship shape the plan a player sees, not only the Thresholds: sequential Districts strung out one past another from the entrance, factional Districts each hanging off District 0's hub and not joined to one another, abandoned as sequential with its collapsed loops gone. Look first at where the relationship could reach the graph or the placement before the cut (the District count's rooms grown per District, the spring's pull toward the parent District), and write the approach in the slice's [design](../design.md) before the code.

## Done when
- [x] `tests/test_district_shapes.py` gains a check over seeds 0-39 at 30 rooms, no theme: no seed draws the same links for two relationships, and on average at least a fifth of the links differ between sequential and factional; the counts before and after in the commit body. `python -m pytest tests/test_district_shapes.py tests/test_districts.py tests/test_district_boss.py tests/test_district_gate.py -q` green.
- [x] Task 1's loop checks and task 3's collapse checks still pass.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser as task 1.
- `layout._seat_links` re-homes a Threshold after placement without re-checking the shape (S-459 task 8); a placement change can lean on it.
- Re-point 456's seeds in the running look list ([`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md), step 456) once the plans move.

## Result
✔ e833c4a0 · card files 70 passed · quick ✔ 6148 passed (14 known failures); gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
