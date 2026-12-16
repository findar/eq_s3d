# 1 — The climax at the deep end

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-432-Req-1](../requirements.md#s-432-req-1). Design proposal 1. Measure before and after: climax depth over the deepest room, per layout (graph, classic, warren) and race, over seeds 1-160.

## Done when
- [ ] Climax depth over deepest, before and after, in the commit body; the climax is the deepest room in nearly every zone, and in a zone with Districts the deepest room of its District (one link short only rarely; a test over seeds 1-40 with the rate in the commit); walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; gating solvable; `record_rooms --check` clean.
- [ ] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 430 owns the conflict pass in `generators/layout.py` and `generators/routing.py`; keep to the climax pick and merge often. Layouts are suggestions: pacing roles never alter geometry beyond what the room graph already does.

## Result

✔ 7be090b9 · quick ✔ 5795 passed (on the S-436 merge, cb51a50e); gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
