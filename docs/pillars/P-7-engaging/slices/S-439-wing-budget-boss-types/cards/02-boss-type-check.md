# 2 — The loader refuses a boss type off the deep room

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-439-Req-2](../requirements.md#s-439-req-2). A climax type is any theme's `climax` in `rules/rooms/purposes.toml`. A [[purpose]] entry whose `kind` is not `deep` and whose `types` name one is refused when the rules load, with an error naming the entry. Check that every shipped entry passes; one that doesn't is a real bug, fixed in the data (step 436 already moved the treasury wing off `vault`). The rule editor (step 417) shows loader errors: check it still does for this one. Another agent is reshaping the rules format: run `git fetch; git log master..origin/master -- rules/ generators/` before you start and before you finish.

## Done when
- [x] A test loads a purposes file with a climax type on a non-deep kind and gets the error naming it; every shipped rules file loads; quick tier under `scripts/heavy.py` (gate and full: the lead's batch).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 owns the wing budget; keep to the loader.

## Result
✔ 0c0e7007 · quick ✔ 5883 passed; gate and full: lead batch; batch d44b9a59 gate ✔ 855 passed, full 8237 passed (its 2 failures, Winding and froglok pillar height, are step 440 task 1's, S-440 task 7)
