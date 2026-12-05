# 1 — Seed by place

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-258-Req-1](../requirements.md#s-258-req-1). Seed the ground jitter and the tree draw from the zone's seed and each place (a cell's coordinates), not from the whole heightfield or a quad index, so an edit to one hill leaves every quad and tree away from it as it was; Sites if the same change reaches them, else name why in the commit.

## Done when
- [x] Wilderness seed 224: one hill raised by an edit; ground materials and trees more than one cell from the change identical before and after (a test); the wilderness, biome and edit tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 248's archive; [docs/LESSONS.md](../../../../../LESSONS.md) on per-cell loops.

## Result
✔ 885ca13c · quick ✔ 4628 passed; gate and full: lead batch; full ✔ 6419 passed (lead batch `971bdaef`)
