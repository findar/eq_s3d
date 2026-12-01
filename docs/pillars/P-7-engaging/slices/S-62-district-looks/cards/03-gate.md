# 3 — Gate and goldens

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
Show the slice changed only what it meant to.

## Done when
- [x] `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` passes.
- [ ] A golden or corpus hash that moves is recaptured only once its spec diff is shown to be the light or the boss
      alone (name each); the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ b3d7c340 · quick ✔ 3591, gate ✔ 750; full: lead batch. No golden or corpus hash moved in quick or gate, none recaptured
