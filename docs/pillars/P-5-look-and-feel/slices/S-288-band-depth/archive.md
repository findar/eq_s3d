# Archive — S-288 Band depth

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A band keeps two rows only while its far edge lands in 20-40 u (`BAND_RANGE`), else one row at the heavier cover to the grid line nearest 29 u: 28.1 u bands 42.4-70.0 u to 15.0-42.4 u, 22 of 35 in 20-40 u (the floor grid is the world's; accepted by the lead) | `a0859f00`, `d51b3456`, `25fcef12` |

## Decisions

1. **Band depth is step 288** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Two rows while they fit stock's drift, else one** (task 1): a band keeps its two rows (`BAND_TILES` 1.5-2.5)
   only while their far line lies in `covered.BAND_RANGE` (20-40 u); otherwise it is the door row alone, at the
   heavier cover, to the grid line nearest `BAND_DEPTH` at least half a tile in (`ROW_TILES` 0.5-2). 14.1 u tiles
   keep two rows (21-35 u); 28.1 u fortress tiles take one row; a tile deeper than 40 u is one row of half a tile to
   a tile and a half.
3. **A one-row band on 28.1 u tiles runs 15-43 u, not always 20-40** (task 1): the floor's tile grid is the world's
   (`geometry` maps floor UVs from world x, y), not the room's, so the wall cuts a tile anywhere and the grid lines
   past it lie a tile apart at any offset; no whole-tile line lands in 20-40 u for about a third of walls (13 of 35). The
   band takes the line nearest 29 u, so it is never more than half a tile (14 u) off stock.

## Follow-ups

- **A one-row band on 28.1 u tiles misses 20-40 u at 13 of 35 doors** (15.0-19.8 or 40.1-42.4 u; raced graph
  moderate 12 and 16, seeds 2001-2010): the floor's tile grid is the world's, so the wall cuts a tile anywhere.
  Laying a built room's floor grid from its walls (`geometry`'s floor UVs), or its walls on the grid, would make
  every such band one whole tile (28.1 u); neither is in task 1's Owns.
- Not looked at in 3D or the client: the one-row bands on fortress floors.
