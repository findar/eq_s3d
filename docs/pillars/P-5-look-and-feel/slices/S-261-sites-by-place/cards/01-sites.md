# 1 — Seat Sites by place

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-261-Req-1](../requirements.md#s-261-req-1). Draw each Site's seat from the zone's seed and its own place (its World point or a cell), checking only the ground under it, so a height change far from a Site leaves it where it was; keep the Site counts and kinds each zone draws today.

## Done when
- [x] Wilderness seed 224 with Sites: one hill raised; every Site more than one cell (150 u) from it unchanged (a test); each kind's share of the Sites at sparse, normal and dense within 2 standard errors of master f092b92c's (two-proportion z) over seeds 1-400 (the lead, replacing "per-kind counts over seeds 1-20 within one"; archive decision 3): largest |z| 1.84 (ruin, normal: 2.6 % -> 1.3 %), every zone's Site count unchanged; the Site and wilderness tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 258's archive.

## Result
✔ 7b82fe27, 37dd29ee, 022f0709 · quick ✔ 4651 passed; Site and wilderness files in full 672 passed; gate and full: lead batch. Every Site past 150 u of the hill unchanged; per-zone Site counts kept; kind shares within 2 SE of master over seeds 1-400 (archive decision 3); full ✔ 6442 passed (lead batch `fdf1d52b`)
