# 1 — Seats, thrones and braziers

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-365-Req-1](../requirements.md#s-365-req-1), [S-365-Req-2](../requirements.md#s-365-req-2), [S-365-Req-3](../requirements.md#s-365-req-3). At fortress seed 2 (room_0's stool, room_4's throne and braziers) find why each happens; keep a seat's footprint clear of every light prop's footprint and flame; put a throne on its dais or platform (a smaller seat first if it won't fit, P-5-206); cap braziers per room by stock's measured count per room area.

## Done when
- [ ] Fortress, temple and tomb seeds 1-40 (decor normal): seats under or touching a light, thrones off their room's point of interest, and braziers per room against stock's count, before and after (none and within after), in the commit; the decor tests in full, `test_decor_bands` included; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 349's archive (prop facing), step 355's (the centre-group spot search); keep the decor bands inside stock's.

## Result
✔ d53669c4 · quick ✔ 5188 passed; decor files in full 697 passed + tomb golden recaptured and passed; gate and full: lead batch. Seats by a light 43 → 0, thrones in front of the boss 59 → 0 of 120, on their dais 37/37; braziers unchanged (fortress 2 room_4: 4, not fixed by 377, follow-up)
