# 1 — Wandering regions

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-254-Req-1](../requirements.md#s-254-req-1). Blend a region's edge into its neighbour over a few quads with seeded smooth noise (vectorised), so a cliff block's footprint wanders; the zoneline gaps, river course and every gate the bowl gate reads stay where they must.

## Done when
- [x] Wilderness seeds 224 and 31337 and an outdoor dungeon: each region's area within 3 % of before, straight runs of 3+ quads along a region edge down and named; the bowl gate and wilderness tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 248's archive; [docs/LESSONS.md](../../../../../LESSONS.md) on per-cell loops.

## Result
✔ cc98aa5b · quick ✔ 4614 passed; gate ✔ 815 passed; full: lead batch; full ✔ 6396 passed (lead batch `4d64990e`)
