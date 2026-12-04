# 1 — Leftovers 3

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-169-Req-1](../requirements.md#s-169-req-1). Fix the largest causes a builder would fix: a host at the degree cap may take a breach in place of a loop it doesn't need, and an own-link clash may move the Threshold's door where every link it has is kept; name the rest.

## Done when
- [x] Step 120's 1440-zone sweep: pairs with no breach before and after, raced and race-less, by cause; every changed build passes the gate; the layout cost before and after; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 149 and 150's archives have the sweep scripts and the cause sort.

## Result
✔ 9be5b209 · no breach 41 -> 35 of 2354 (raced 34 -> 28, race-less 7 -> 7): deg cap 9 -> 7, own-link 4 -> 2, lost 4 -> 2, none worse; 11 changed builds pass the gate; layout 1.53 -> 1.56 s on zones short of a breach, others unchanged; no golden moved · quick ✔ 4161 passed; gate and full: lead batch; full ✔ 5885 passed (lead batch `2f9e8aea`)
