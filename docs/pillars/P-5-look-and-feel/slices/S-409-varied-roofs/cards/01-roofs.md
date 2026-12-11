# 1 — Varied ceilings in Box rooms and low rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-409-Req-1](../requirements.md#s-409-req-1). Give a Box room of a varied-roof race the same ceiling relief an Outline room gets (low poly: a few raised or lowered roof panels, not a smooth curve), and let a low room vary upward (a raised bay) where `MIN_HEAD_H` forbids a fall.

## Done when
- [ ] Ceiling spread per race (step 406's measure) before and after over seeds 1-20 (moderate, 12 rooms), gnoll, froglok and sarnak at or within tolerance of stock and the other races unchanged; triangle counts before and after (low poly); the gate's walk and quality checks over the same draws; quick tier green; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 406's archive (roof profiles, `MIN_HEAD_H`); low poly; never loosen a check or swap a seed.

## Result
✔ 94926a27, d60cc787, 2082d167 · quick ✔ 5371 passed; gate and full: lead batch. Spread gnoll .42→.54, sarnak .28→.42, froglok .35→.35 (short of 0.4: archive Follow-up 1); others 140/140 identical; walk and quality 20/20.; batch 60d39736 gate ✔ 855 passed, full ✔ 7602 passed
