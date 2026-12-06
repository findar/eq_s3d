# 1 — Write the blend

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-268-Req-1](../requirements.md#s-268-req-1). Write a wilderness's ground as step 247's design says: a `<a>2<b>` material per ground pair that meets (two diffuse textures, `Opaque_MPLBlend.fx`, as stock's `beaststone2dirt`), the boundary quad on it with weight 0 or 1 per vertex in u and the tiling UV in the extra floats, `.ter` version 3; every other quad as today. Read stock blend materials (step 247's survey) for the exact property names and value types.

## Done when
- [x] Wilderness seeds 224 and 31337: every quad where two ground layers meet carries a blend material with both textures; the `.ter` round-trips through `core/ter.py` (a test) and our reader reads it back as stock does (one stock v3 blend zone read as the reference); the format gate passes; the wilderness, TER and export tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 247's design and archive; [docs/LESSONS.md](../../../../../LESSONS.md) on the format facts.

## Result
✔ 6eb9245b, 1b7b9c76 · quick ✔ 4706 passed; gate and full: lead batch; full ✔ 6478 passed (lead batch `43fb4add`)
