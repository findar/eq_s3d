# 1 — Swap the export's x and y

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-420-Req-1](../requirements.md#s-420-req-1). Prove the frame first from stock data (a stock EQG zone's `.ter` against its server `.map` in `F:\emu\server\mapsase`, read only; and its client in-game map `maps/<zone>.txt` against the `.ter`), then write the safe point and door positions as (build y, build x) and each door's heading mirrored to match, and the in-game map files in whatever frame stock's use. Correct LESSONS's entry with the proof.

## Done when
- [x] The frame proof (three stock zones' `.ter` and `.map` bounds, and one client map file) in the commit; `pytest tests/ -k "sql or export or eqmap or door"` passes with the swap pinned by a test (a build's safe point lands, swapped, inside its entry room); `python main.py export` of a lava_forge build writes a safe point inside its entryway in the server's frame.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to `F:\emu\server` or `F:\everquest_rof2`; read only. A door's heading turns with the swap (a mirror reverses the turn).

## Result
✔ 58d6ee15 · quick ✔ 5409 passed; gate and full: lead batch; batch 0698ed93 gate ✔ 855 passed, full ✔ 7794 passed
