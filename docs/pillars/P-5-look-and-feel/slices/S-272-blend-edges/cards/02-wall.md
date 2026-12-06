# 2 — Hard at a wall

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-272-Req-1](../requirements.md#s-272-req-1). Don't blend a quad whose face is steeper than 75 degrees: the change cuts hard there, as stock does on a wall; gentler breaks still blend.

## Done when
- [x] Wilderness seeds 224 and 31337: no blend quad steeper than 75 degrees (a check named in the commit), the count of blend quads named before and after; the wilderness and TER tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 247's design table.

## Result
✔ a455b433 · quick ✔ 4710 passed; gate and full: lead batch; full ✔ 6490 passed (lead batch `2edd8533`)
