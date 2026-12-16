# 1 — Shape a natural mouth

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-374-Req-1](../requirements.md#s-374-req-1), [S-374-Req-2](../requirements.md#s-374-req-2). Jitter the mouth's rim and the tunnel's first stretch (sides and roof) with a seeded, low-frequency wobble so the opening is irregular and the roof overhangs the floor a little; blend the hill's cut faces into the rim instead of flat slanted planes. Measure stock cave mouths (for example Befallen's or Runnyeye's outside, Kithicor's caves) for width, height and how ragged the rim is, if readable.

## Done when
- [x] Outdoor dungeon seeds 1-20 at small and huge: the walk from the Spawn to the tunnel passes (no new jump), faces per mouth before and after against stock's, and a render of seed 1's mouth before and after, in the commit; the outdoor dungeon and walk tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- LESSONS: low poly; a hill stays whole over rooms (step 99); never a per-cell Python loop.

## Result

✔ e9b9f2d3 · quick ✔ 5181 passed; gate and full: lead batch; full ✔ 7367 passed (lead batch `95e10a91`)
