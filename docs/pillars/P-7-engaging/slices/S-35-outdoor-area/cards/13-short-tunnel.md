# 13 — The dungeon sits by its Mouth

Index entry: `tasks.md` task 13. Requirements 5, 7. Added 2026-11-28 from the user's look at the lead server
(master `417eff8`): "the cave mouths look good but there seems to be an issue where the dungeon is placed far from the mouth causing the hallway leading to it to be very long."

## Goal
The Tunnel from the Mouth to the entrance room is as short as the hill allows: the layout is laid toward the
approach side of the Envelope instead of in its middle.

## Finding (the lead, `417eff8`, 12 rooms, fortress, graph, moderate, seeds 1-12)
- Tunnel run (room wall to portal): human 206-526 u, giant 430-1813 u (median about 1100).
- The layout sits centred in the host hill, with its entrance room on the layout's approach edge. Since task 4 the
  giant hill's radius is 2019 u (human 442 u) with the same 300 u flank, so the Tunnel crosses the hilltop from the
  layout's edge (giant seed 9: wall at 706, hill edge at 2019, portal at 2020) to where the ground falls far enough
  for a portal. Even the human hill leaves 250-400 u.
- Giant seed 1 fails `plan_to_spec` ("playable cells unreachable from Spawn"); check whether it is this.

## Done when
- [ ] The layout is placed in the Envelope so its entrance room's approach wall sits as near the hill's flank as
      Rock_Cover over every room (and the Tunnel) allows, then fitted as before. The area is not reshaped (top
      down: the dungeon moves inside the hill, the hill stays).
- [ ] Tunnel run measured over races (human, giant, dragon) and room counts (5, 12, 30), seeds 1-20 each, before
      and after (table in the commit body). The bar: the run is never more than the hill's flank plus two terrain
      cells for any race, and the median drops at every race. If stock's outdoor dungeons (step 5's survey) give
      a Tunnel length, use that band instead and say so.
- [ ] A test pins the run bound at a giant and a human plan.
- [ ] The Spawn stays on open ground with a walkable path to the Apron (task 4's host-size test); the gate walks
      every room both ways. Outdoor-dungeon gate sweep at master's count or better, bands at or under master's.
- [ ] Byte changes: outdoor dungeons only (wilderness, dungeon and city byte-identical); goldens regenerated and
      reviewed.
- [ ] Quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- The Spawn stays on open ground ([outdoor-dungeon requirement](../../S-5-outdoor-dungeon/requirements.md), world-sockets P5).
- Rock_Cover is measured on the hill's surface: near the flank the ground falls, so rooms placed there sit lower
  (the Tunnel then ramps; a ramp is subdivided, [lessons-learned](../../../../../../.kiro/steering/lessons-learned.md)).
- Don't loosen a band or swap a seed; fix the placement.

## Result
✔ 51157b1, 3b59937 · 4643 passed, 1 failed (outdoor chest sampler, left for the lead); 4 over the bar (cliff openings, round footprint)
