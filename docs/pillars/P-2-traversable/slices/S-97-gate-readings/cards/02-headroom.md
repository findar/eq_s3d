# 2 — Headroom by area

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-97-Req-2](../requirements.md#s-97-req-2). Split a floor face partly under a low ceiling, or judge the covered share, so only the covered part drops.

## Done when
- [ ] A test with one big floor face half under a plinth; gate verdicts over step 83's 120 builds and the 160 temple and stacked builds, before and after.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Depends on task 1 only for the shared file: run it after task 1.

## Result
✘ not landed: no per-face reading keeps the 160 temple builds (archive decision 3); the face cut is a follow-up
