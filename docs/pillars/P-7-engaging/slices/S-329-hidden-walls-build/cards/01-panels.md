# 1 — Place and build the panels

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-329-Req-1](../requirements.md#s-329-req-1). Build the design's sections 2 and 3: the `hidden` record, placement in the design's order (secret room, loop shortcut, climax back way, District link) on a salted stream, the 2 u slab in the doorway with every face passable and the room's wall texture, `rof2check` letting `hidden_` materials be passable; a regression test that a panel doesn't block the flood or continuity.

## Done when
- [ ] Hidden walls by placement over graph moderate 12 seeds 1-40 and raced seeds 2001-2010 (counts in the commit); the walk gate reaches what it did; the layout, geometry and rof2check tests in full; goldens recaptured with what moved named (a build with none placed keeps its bytes, or the change is named).
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [S-325 design](../../S-325-hidden-walls/design.md) sections 2 and 3.

## Result

✔ 72460915 · quick ✔ 5018 passed; gate and full ✔ 7223 passed (lead batch `7956c972`)
