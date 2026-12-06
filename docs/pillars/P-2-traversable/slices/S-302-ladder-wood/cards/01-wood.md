# 1 — Zone's wood

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-302-Req-1](../requirements.md#s-302-req-1). Give a generated zone's ladder the zone's own wood (its theme's timber or plank material) or metal where the theme is built of metal, instead of the Site timber texture.

## Done when
- [x] Each dungeon theme that can place a ladder: the ladder's material named per theme (a table in the commit), each in the build's texture manifest; the ladder and texture tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 242's archive.

## Result
✔ 24a7db6c · quick ✔ 4868 passed; ladder and texture tests in full 72 passed; no golden moved (no build places a ladder yet); gate and full: lead batch; full ✔ 6681 passed (lead batch `9263ff64`)
