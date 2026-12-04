# 1 — Water against the server

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-206-Req-1](../requirements.md#s-206-req-1). Compare each EQTZ zone's water areas with the local EQEmu server's `.wtr` maps (under `F:/emu/server`, read only), find the scale's part, fix `regions` to match, and name each zone whose water moves.

## Done when
- [x] Every EQTZ zone with water and a `.wtr` compared before and after (points inside agree); a test from one zone's numbers (no client art committed); the surveys that read water re-run where a figure moves.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 185's archive has the reader.

## Result
✔ 54f21864 · quick ✔ 4230 passed; gate and full: lead batch; full ✔ 5986 passed (lead batch `00cbfaa3`)
