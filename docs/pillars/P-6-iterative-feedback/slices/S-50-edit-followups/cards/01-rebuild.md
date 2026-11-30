# 1 — A rebuild keeps the edits

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-50-Req-1](../requirements.md#s-50-req-1). Find why a `rooms_seed` rebuild drops the purpose and lock edits
([step 18 decision 10](../../S-18-edits/archive.md#decisions)) and carry them through.

## Done when
- [ ] A test edits a version (a purpose and a lock), rebuilds with a new `rooms_seed`, and finds both edits. Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ a731659 · 4780 passed
