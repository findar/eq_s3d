# 2 — Warm the floor

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-69-Req-2](../requirements.md#s-69-req-2). When a build's room view opens, prepare its kept floor in the background so the first reroll finds it.

## Done when
- [x] First reroll time on the pinned outdoor dungeon before and after in the commit (under 2 s after the view opened); the verdict the same.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 73 edits other functions in `server/app.py`; touch only the room view route.

## Result
✔ 5153e53f · quick ✔ 3834 passed; first reroll 2.2 s to 0.34-0.38 s; gate and full: lead batch; full ✔ 5226 passed (lead batch `e1e05dd6`)
