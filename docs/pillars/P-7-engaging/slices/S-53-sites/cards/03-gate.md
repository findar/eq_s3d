# 3 — Gate, bands and time

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
Show the slice changed only what it meant to.

## Done when
- [ ] `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` passes; wilderness generate time over the
      step 13 seeds before and after in the commit (no budget raised).
- [ ] Any golden or corpus recording that moves is re-recorded only once its diff is shown to be Sites alone (say
      which, with `record_worlds.py --check` / `record_rooms.py --check` clean after); the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 1357dba · 750 passed (gate), 4782 (full) · STEP10 x3, wilderness golden and 6 room fixtures re-recorded, each Sites alone; record_*.py --check clean
