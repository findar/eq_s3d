# Archive — S-66 Outdoor dungeon fixes

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Outdoor dungeon fixes is step 66** (the user, 2026-11-30: "Keep on going maximum speed ahead"). Opened from open items whose files no step in flight owns.
2. **The retry's raised try keeps its -inf** (task 1): a try whose layout raised reads gap -inf so it is planned
   first; the order key now floors only a finite gap. Builds with no raised try among the nearer ones are unchanged.
3. **The Sizes count up from the host** (task 2): within stock's range (host ≤ the huge Size's 2500 u) each Size above
   small stands two matrix cells over the one below, its aspect stretching it two cells past that; small keeps the
   host's zone. Human 5 rooms: small 1800, medium 2100, large 2400, huge 2700 u short side. A host past huge stays
   square at the host's size, whatever the Size (step 35).
4. **An unbacked approach grows the zone, not the shift** (task 2): `host_zone_size(landform, edges=...)` grows the
   zone until the centred hill's half zone keeps the gap (+600 u on every host measured); the hill still never moves
   toward an exit.

## Follow-ups

- **Wire the unbacked zone in.** `outdoor_dungeon_spec` (and `world_for`'s default zone) must pass the Rim's edges to
  `host_zone_size`; outdoor_dungeon.py was step 60's while task 2 ran, so a built unbacked approach still keeps the
  short gap until that line lands (P-7-49 stays open until then).
- **Past the huge Size every Size is the host's square.** A human 12 host's huge zone (3000 × 3300 u) now outgrows a
  human 30 host's (2700 u, every Size).
