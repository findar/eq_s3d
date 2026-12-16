# 2 — The way goes down

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-432-Req-2](../requirements.md#s-432-req-2). Design proposal 3. Do the graph rule weights first (S); classic's Level per depth band second.

## Done when
- [ ] Level changes on the route to the climax over seeds 1-160, before and after, near stock's two; walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; vertical gate tests green; `record_rooms --check` clean.
- [ ] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Ramps must be subdivided and elevation bounded by the corridor run ([`docs/LESSONS.md`](../../../../../../docs/LESSONS.md), "Geometry / fields").

## Result

✔ cbc96c3b · quick ✔ 5795 passed (on the S-436 merge, cb51a50e); gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
