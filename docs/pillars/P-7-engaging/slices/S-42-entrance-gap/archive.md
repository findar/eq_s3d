# Archive — S-42 Entrance gap

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Entrance gap is step 42** (the user, 2026-11-29: "when we generate entrances they are closer to the edges of zone, this doesn't make for a good player experience.  we should consider what a reasonable gap might be"; then "Open step 42"). Measure stock's gap and walk first, then
   grow the area to it; the Spawn moves to the approach's far end.
2. **Targets: gap 352 u, Spawn walk 708 u** (task 1, `entrance_gap` in `styles/outdoor.json`): the p50s of stock's 86
   faced outdoor-dungeon ways in, from the way in to the walked edge straight out, and from the safe point or zone-in to
   the way in. Wilderness and zoneline ways in run far longer (p50 1816 u, 1820 u); the dungeon group is the like-for-like.
3. **The hill moves back by whole cells, to the cap** (task 2): a backed approach shifts the hill away from its
   approach edge by whole built cells, all the way to what the back mountain allows, once the base shift falls short
   of the gap. A fractional shift turned 35 cliff openings into Mouths. `host_zone_size` adds two cells until the gap
   holds; the default hill's zone is 1800 u (was 1200). The gap rows are reserved, so no cliff band or lava sits in front.
4. **An unbacked approach stays centred** (task 2): with no mountain behind, moving the hill pushes it into the exit
   opposite, so it keeps the old placement and the old gap.

## Follow-ups

- An unbacked approach (no mountain behind the hill) keeps the old gap; none of the 450 measured builds had one.
- Human Small and Medium hosts both get the 1800 u zone, so those Sizes no longer differ in zone size.
