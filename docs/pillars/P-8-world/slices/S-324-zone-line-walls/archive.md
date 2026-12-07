# Archive — S-324 Zone line walls

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Survey of 36 outdoor zones: one invisible `M0000_MDF` shell (lid, floor, sides across open ground), zone lines about 18 u in front of it; a design, built in [step 326](../S-326-zone-walls-build/tasks.md) | `60baa7c2`, `91c06385` |

## Decisions

1. **Zone line walls is step 324** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock bounds every Classic-Velious outdoor zone with one hidden shell** (task 1): `M0000_MDF` (render method 0, solid), a lid, a floor and plumb sides; 88% of the sides cut level ground that goes on past as scenery; zone lines sit against the sides, reaching a median 18 u in front. Numbers in `60baa7c2`; uses in [`design.md`](design.md).

## Follow-ups

- **Client check of a hidden wall**: a test zone with one wall in `Boundary.fx` and one in `Alpha` over a clear texture, walked into on the local EQEmu server (does it block, draw nothing, need a lid and floor). Human task; first in any build step. It is [step 326](../S-326-zone-walls-build/tasks.md)'s task 5.
- **Real invisible walls in the wilderness**: a `vista` edge, the river seal as collision (today an `APV` box, not collision), a wall behind each zone line with its `ATP` region as a gate; the files are in [`design.md`](design.md) "What a build must learn". Built in [step 326](../S-326-zone-walls-build/tasks.md).
- **The walk gate ignores a wall on a shared edge**: `_seam_joins` tests walls only across seams, so a wall on uncut ground doesn't stop the flood; needed before any hidden wall ships. Built in [step 326](../S-326-zone-walls-build/tasks.md).
- **Maps outline the play area**: stop at the walls, not the terrain's edge (stock NK map draws only inside its shell). Built in [step 326](../S-326-zone-walls-build/tasks.md).
