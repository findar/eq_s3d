# 1 — Trees

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-113-Req-1](../requirements.md#s-113-req-1). Batch placement's draws so the stream is unchanged, and cut the clip and hashing work.

## Done when
- [x] 41 cases identical as step 96 checked them; the trees' added time alone before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 96's archive has the profile and its identity script.

## Result
✔ ea520ca8 · 41 of 41 identical (70622 trees); added CPU 1.64/1.70 to 1.45/1.58 s (loaded machine); coverage 910 to 718 ms, placement 317 to 258 ms, tree GLB node 504 to 253 ms; quick ✔ 4057 passed; gate and full: lead batch; full ✔ 5776 passed (lead batch `2fb6152e`)
