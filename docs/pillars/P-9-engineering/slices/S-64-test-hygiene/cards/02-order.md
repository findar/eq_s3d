# 2 — Order and thorough failures

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-64-Req-2](../requirements.md#s-64-req-2). Find each failure's cause: `test_versions` after the `rooms_seed` rebuild
test on one worker (`-p no:randomly -n 0` with both, in that order); the two thorough failures from their Hypothesis
example. Fix the code where the code is wrong; where the test claims too much, show why in the commit.

## Done when
- [x] `test_versions` passes run right after the rebuild test; `pytest <both thorough tests> --hypothesis-profile
      thorough` passes three times; each failing example pinned as an `@example`.
- [x] Quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ c2ed631 · quick ✔ 3574 passed; gate and full: lead batch; full ✔ 5183 passed (lead batch `8a267e0`)
