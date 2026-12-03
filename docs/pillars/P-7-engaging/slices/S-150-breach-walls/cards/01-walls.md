# 1 — Another wall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-150-Req-1](../requirements.md#s-150-req-1). For a pair whose every candidate clashes with its own pair's link, try the breach's door on another wall of the shared room (or the Threshold's door, where moving it keeps every link it has); and order second breaches so none takes another pair's only one (race-less classic 24 seeds 2036 and 2037).

## Done when
- [x] Step 120's 1440-zone sweep: pairs with no breach before and after, raced and race-less, and the 25 own-link pairs and 3 made-worse pairs by name; every changed build passes the gate; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 149's archive has the sweep scripts and the cause sort.

## Result
✔ 6d36859b, cfee0310 · no breach 66 -> 41 of 2354 (raced 43 -> 34, race-less 23 -> 7), 25 fixed, 0 worse, 42 changed builds pass the gate, no golden moved · quick ✔ 4129 passed; gate and full: lead batch; full ✔ 5859 passed (lead batch `a5b57c39`)
