# 1 — Mark the zone-in

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-364-Req-1](../requirements.md#s-364-req-1). Add a zone-in marker at the safe point on the Map (a small symbol and label kept clear of the others, using step 353's fast label search) and a point on the in-game map, as stock maps mark zone lines.

## Done when
- [x] Raced 2001-2010 and plain 1-40: a marker on every Map and in-game map, at the safe point, no label overlap, in the commit; the mapview tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 346's archive; step 353's (the label search).

## Result
✔ 764a9d8c, 9a241e17 · quick ✔ 5153 passed; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
