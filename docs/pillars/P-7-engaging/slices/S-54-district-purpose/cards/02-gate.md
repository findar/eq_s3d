# 2 — Gate and goldens

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
Show the slice changed only what it meant to.

## Done when
- [x] `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` passes.
- [x] A golden or corpus hash that moves is recaptured only once the spec diff is shown to be the condition alone (name
      each); the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 4823d08 · gate 750 passed, full 4787 passed / 11 skipped (one heavy.py lock); no golden or corpus hash moved, none recaptured
