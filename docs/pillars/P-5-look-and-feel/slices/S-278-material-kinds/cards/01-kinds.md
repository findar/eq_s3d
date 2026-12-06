# 1 — Kind every material

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-278-Req-1](../requirements.md#s-278-req-1). Give every library surface a kind, built (tile, flagstone, brick, planks, cobble) or natural (dirt, grass, mud, sand, rock, snow), and make `ground_blend` refuse a pair that isn't natural to natural (an error, so a future built path or District floor can't fade by mistake).

## Done when
- [x] Every library surface has a kind (a test); every blend pair over wilderness seeds 224 and 31337 and outdoor dungeon seeds 1-10 is natural to natural (a test); a built material handed to `ground_blend` raises (a test); no golden moves; the wilderness, ground blend and texture tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md), the blend rule.

## Result
✔ 38d1e2bd · quick ✔ 4769 passed; related files in full 1680 passed; gate and full: lead batch; full ✔ 6543 passed (lead batch `65a1bb50`)
