# 1 — Measure stock's zone rows

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-47-Req-1](../requirements.md#s-47-req-1). Read the EQEmu `zone` table's stock values (the local server's database
under `F:\emu\server`, read only; or its SQL dump) for the classic to PoP zones, grouped by indoor dungeon, outdoor
and city. Record per group the common `ztype`, sky, fog colours and distances, clip planes and outdoor flags.

## Done when
- [x] The survey script writes the block into `styles/`; a test reads it and finds every group.
- [x] The commit body lists the values and the zones per group. Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to the server's database or copy files into `F:\everquest_rof2` ([AGENTS.md](../../../../../../AGENTS.md), "Local test environment").

## Result

✔ ef73d09 · quick 3408 passed
