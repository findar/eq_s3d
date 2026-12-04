# 1 — Read EQTZ

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-185-Req-1](../requirements.md#s-185-req-1). Read the `EQTZ` text ZON (object placements) and the terrain it names (`F:\everquest_rof2`, read only), and let both stair surveys load those zones; re-run the well survey.

## Done when
- [x] The 53 EQTZ zones: how many read before and after; the well survey's stairs and shares before and after (`styles/dungeon.json` updated if they change); a test of the reader; no client art committed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 177's archive names the zones missed.

## Result
✔ c5e2f6dc, d4e30e36 · EQTZ read 0 -> 53; wells eqg 111 -> 128 dungeons, 631 -> 667 stairs, shares unchanged · quick ✔ 4202 passed; gate and full: lead batch; full ✔ 5926 passed (lead batch `d4904798`)
