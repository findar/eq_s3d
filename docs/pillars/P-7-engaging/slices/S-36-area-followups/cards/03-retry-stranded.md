# 3 — An unpinned generate redraws a stranded area

Index entry: [`tasks.md`](../tasks.md) task 3. [S-36-Req-3](../requirements.md#s-36-req-3). Open item [P-9-18](../../../../P-9-engineering/OPEN.md#p-9-18).

## Goal
A `StrandedAreaError` is a plan error like the others: an unpinned generate draws a fresh seed; a pinned one returns the 422 with its reason (step 35 task 15).

## Done when
- [ ] `StrandedAreaError` is retried wherever `EnvelopeFitError`/`EntranceError` are (`PLAN_ERRORS`, and the wilderness generate path if it raises there too); a test forces one stranded draw and sees the next seed build.
- [ ] A pinned seed still returns the 422 with the reason (`tests/test_server.py`).
- [ ] No byte change to any build; quick tier.

## Result
