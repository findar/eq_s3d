# 2 — The area keeps the gap, the Spawn at the approach's far end

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-42-Req-2](../requirements.md#s-42-req-2) and [S-42-Req-3](../requirements.md#s-42-req-3) at task 1's targets. Today
`host_zone_size` grows the zone by the hill's reach and keeps a 1200 u zone's approach in front of it, so the portal sits
about 340 u from the grid's edge (W-facing cases of steps 36, 37 and 40) and the Spawn 80 u from the portal. Size the zone,
and place the host in it, so the way in has at least the target gap of open walkable ground to the edge on its approach
side (the Rim's foot, not the grid's edge), whichever side the approach is on; put the Spawn at about stock's walk from the
way in, on the approach, facing it.

## Done when
- [ ] Gap and Spawn distance before/after over human/giant/dragon x 5/12/30 rooms x each Size, seeds 1-10, in the commit
      body; every case at or over the target, none of the way ins changing kind (cliff opening or Mouth) for the gap alone.
- [ ] The Tunnel bar (380 u) and steps 36, 37 and 40's acceptance cases keep their way in; where a case changes, say why.
- [ ] Planning and build time within the budgets (a bigger zone costs terrain: give the vertex and time change).
- [ ] Quick tier; `-m gate` and the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened gate or bands, no seed swaps, root causes.
- The Rim, `zoneline_gap` cells and the scarp's forecourt (step 36) all sit on the approach; keep them walkable and joined.

## Result
✔ cb44a47 · 4728 passed (full), 750 gate
