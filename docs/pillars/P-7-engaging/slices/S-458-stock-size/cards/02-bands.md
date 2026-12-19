# 2 — Quality bands past 30

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-458-Req-2](../requirements.md#s-458-req-2). Extend `scripts/quality_sweep.py`'s room counts and rows to 60 and sweep it (under the heavy-run lock) for every key, plain and `--districts`; add a 31-60 row to each band table in `generators/quality.py` by the rule the 23-30 rows were set by ([design](../design.md#quality-bands-past-30)). Measurements in the commit body.

## Done when
- [x] The sweep's expected Draws per generate at 31-60 are no worse than at 23-30 for any key (commit body).
- [x] `python -m pytest tests/test_quality.py -q` green.
- [x] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Rows at 30 and below must not move: no golden or recorded room should change.

## Result
✔ 4c4b561c · test_quality 30 passed; quick ✔ 6126 passed (the 11 failing are other sessions'); gate ✔ 6b33db2c 920 passed; full ✔ 6b33db2c 8503 passed (the 15 failing also fail at cf256b68, before this slice)
