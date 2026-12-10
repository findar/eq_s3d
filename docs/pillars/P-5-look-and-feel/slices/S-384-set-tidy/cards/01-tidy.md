# 1 — Tidy the sets

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-384-Req-1](../requirements.md#s-384-req-1), [S-384-Req-2](../requirements.md#s-384-req-2), [S-384-Req-3](../requirements.md#s-384-req-3). Apply step 365's seat-light spacing in the room tools' move; add the defining set to `DecorRules.expected` and `draw-decor`; draw a one-of set (a forge) once per room; let a blocked far end fall back to the rest of the room's free floor.

## Done when
- [x] Moves that put a seat by a light (none after), expected against placed counts for typed rooms, second forge sets drawn, and defining sets missed (themes with forges, barracks, laboratories, seeds 1-40) before and after, in the commit; the four-salt dungeon bands (step 355's `bandsalt.py`) inside; the decor and room-tool tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 365's and 381's archives (their measure scripts in `s365/`, `s381/`).

## Result
✔ 062ad3ee · moves by a light 553 → 0 of 8410, second forge sets 6 → 0, defining sets missed 1 → 0 (seeds 1-40, nine themes); dungeon bands inside at four salts; decor and room-tool files in full 752 passed, record checks clean, no goldens moved · quick ✔ 5206 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
