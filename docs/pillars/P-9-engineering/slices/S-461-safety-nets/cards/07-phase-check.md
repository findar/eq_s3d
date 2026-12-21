# 7 — A fresh session checks the phase

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
A session that did none of the work runs the full corpus and the commit check itself, against [phase 1's "Done when"](../../../../../REARCHITECTURE.md#phase-1-safety-nets).

## Done when
- [x] Each "Done when" clause has its command and output summary in [`archive.md`](../archive.md) "Notes"; the batch gate and full runs are green or their failures are the known ones.

## Pitfalls
- It doesn't take the workers' reports as proof.

## Result
✔ every clause passes at `0bddd5e0`; 9 holes in the checks are in the archive's Notes
