# 6 — A fresh session checks the phase

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
A session that did none of the work checks [phase 4b's "Done when"](../../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs) itself.

## Done when
- [x] Each clause has its command and result in [`archive.md`](../archive.md) "Notes"; the batch gate and full runs are green or their failures are the known ones.

## Pitfalls
- Try packs the tests don't have: a real CC0 model, a broken one, two packs with the same model name.
- Read the deleted tests' diff: was anything lost that still matters?

## Result
✔ c82e4525 · every clause holds; corpus 47 of 47, with and without the install; decor quick 727 passed
