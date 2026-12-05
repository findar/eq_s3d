# Archive — S-249 Door-line seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A plain seam corridor takes the rougher room's textures its whole length, so its texture change lies at the finer room's door: floor seam on a door line 0.675 to 0.944 over dungeon seeds 1-10, none partway down a corridor; geometry hashes identical | `63beef1c`, `99696999` |

## Decisions

1. **Door-line seams is step 249** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A plain seam wears the rougher room's look; a frame keeps one each side** (task 1). The only floor seams off a door line were unframed Seams mid-corridor (0.30 of dungeon floor seam length, dungeon seeds 1-10); a frame's line is a doorway and stays. The seam's break, winding and mesh split at its line are unchanged, so geometry is byte-identical; the texture now changes at the finer room's door, as a corridor without a transition already did. On a door line: 0.675 to 0.944 (the rest is 1 u raster bits at jamb corners). Cities built no floor seams (one floor material).

## Follow-ups

- **A corridor's end floor overlaps its room's floor by 2 u, coplanar.** Where their materials differ (a rough corridor into a built room) the door-line seam z-fights over that 2 u strip (dungeon 9: the stair's top landing, y -44 to -42). Fixing it moves geometry (end the corridor floor at the room's wall plane, or split the overlap), so it is out of this step.
- **Wall seams at a door are T-junctions**, so the stock survey's shared-edge measure (`wall_corner_share`) can't see them on our meshes; measuring them needs a raster like the floor's.
