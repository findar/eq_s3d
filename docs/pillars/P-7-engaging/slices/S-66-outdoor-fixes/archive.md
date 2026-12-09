# Archive — S-66 Outdoor dungeon fixes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The placement retry's raised try keeps its -inf: dragon 30 moderate seeds 1-40 all gate first try | `931a79a6` |
| 2 | Each Size its own zone again; an unbacked hill's zone grows until it keeps the gap | `173e3124`, `c47d7c8a` |
| 3 | The `outdoor_dungeon` golden recaptured at the medium Size's new zone | `aa0a7948` |
| 4 | Acceptance: [step 66](../../../../acceptance/S-66-outdoor-fixes.md) | `7c3b52bb` |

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
   toward an exit. `outdoor_dungeon_spec` (through `host_for`) and `world_for`'s default zone pass the Rim's edges.

## Follow-ups

- **Past the huge Size every Size is the host's square.** A human 12 host's huge zone (3000 × 3300 u) now outgrows a
  human 30 host's (2700 u, every Size).
