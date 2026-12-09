# 1 — Fade dirt into dry grass

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-358-Req-1](../requirements.md#s-358-req-1). At seed 31337 (size small) find why dirt meets dry grass hard (a pair missing from the blend order, step 345's 2-of-4 corner rule cutting it, or the dirt laid per quad) and fade it as grass fades, the edge off the grid (step 248's jitter).

## Done when
- [x] Seeds 31337 and 224 at size small and default: hard natural-to-natural edges by ground pair, before and after (none between natural grounds after), in the commit; the ground blend and wilderness tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 345, 334 and 248 archives.

## Result
✔ fee97936, 12276c1b · quick ✔ 5139 passed; the 44 files importing wilderness.build in full ✔ 1680 passed; gate ✔ 815 passed; full ✔ 7333 passed (lead batch `2db70742`)
