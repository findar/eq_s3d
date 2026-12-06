# Archive — S-292 Room floor grid

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A built room's floor tile grid starts at its own wall corner toward its bands (`covered.floor_grids`, `geometry._lay_floor_grid`); bands and collapse patches lie on it; natural floors keep the world grid: 34 of 35 bands exactly one tile, the other 37.9 u (step 288: 22 of 35 in 20-40 u); seams and the walk gate unchanged over 50 builds | `95a71b75`, `2c6a3706`, `74aad98a` |

## Decisions

1. **Room floor grid is step 292** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A built floor's grid starts at its wall corner toward its bands** (task 1, `95a71b75`): `covered.floor_grids`
   gives each built room an origin, x at the west wall unless only the east has a band, y at the south unless only
   the north; `geometry.MeshBuilder._lay_floor_grid` maps the room's floor, covered floor and dais-top UVs from it,
   and the bands, their ends along the wall and the collapse patches use the same grid. Natural floors keep the
   world's grid (`covered.WORLD`). Raced graph 12 and 16, seeds 2001-2010: 35 of 35 bands 20-40 u or one tile (was
   22 of 35), 34 exactly one 28.1 u tile.
3. **A room with bands on two opposite walls gets whole tiles at one of them only** (task 1): the far band's depth
   depends on the room's size mod the tile, whichever wall the grid starts from. The one case (12 rooms, s2006
   room_6, N and S) lands at 37.9 u, inside 20-40.
4. **A corridor's floor keeps the world's grid** (task 1): its texture now shifts against a built room's exactly at
   the door line (the corridor's trimmed end), never past it; `floor_seams` classes and walk-gate verdicts are
   unchanged over 50 builds (door 79, cover 35).
5. **The goldens moved by the floor UVs alone** (task 1, `2c6a3706`): 12 `.eqg` hashes, each the old hash again
   with `_lay_floor_grid` switched off. The room recording `outdoor_tomb_goblin` moved too: its collapsed gallery's
   rubble patch edges are on the room's grid now, so the floor cuts split its walls at other points (133 to 144 wall
   faces); re-recorded.

## Follow-ups

- **Bands on two opposite walls of one room** can still miss 20-40 u at the far wall (none does in the sweep; one
  case, 37.9 u). Setting room sizes to whole tiles (the layout's job, not this step's Owns) would close it.
- **A built corridor's floor grid is the world's**, so a laid corridor floor in the same material as its built room
  shows a texture offset at the door line. Laying a corridor's grid from its door would hide it.
- Not looked at in 3D or the client: fortress floors laid from their wall corners, the one-tile bands.
