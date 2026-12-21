# 6 — A linter and a type check on core

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-461-Req-5](../requirements.md#s-461-req-5). `ruff` from a recorded baseline, so only new findings fail, and a type checker on `core` only.

## Done when
- [x] Both commands exit 0 on master and non-zero on an added finding; both run in the workflow.
- [x] No generator file is reformatted.

## Pitfalls
- Not a clean-up: findings already there go in the baseline.

## Result
✔ `4b08d56d` · 0 new findings, 163 known; a probe file with two mistakes exits 1; no file reformatted
