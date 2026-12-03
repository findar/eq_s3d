# Archive — S-131 Stair share

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The spiral draw counts the overlap's spirals (`SPIRAL_DRAW` 4.96 %): 7.7 % of dry stairs over step 118's 240 builds | `9a3e065e` |
| 2 | The gate asks a planned stair for the corridor's full height over its flights, walked either way; a flight walked down is built as the flight walked up from its foot | `0f73ee5a`, `4ef36466` |

## Decisions

1. **Stair share is step 131** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The gate asks a planned stair for the corridor's height over its flights and landings** (task 2, P-2-53):
   `check_connector` fails "no headroom" under `cor.height - HEAD_TOL` on the walk between the flights' first rise and
   last, up or down; the level ways in and out keep the player's height (a doorway's frame carries its lintel 2 u under
   the corridor's ceiling). `classify_corridor` predicts the full height for a planned stair either way; a hand-count
   stair walked down keeps its riser less.
3. **A flight walked down is the flight walked up from its foot** (task 2, `MeshBuilder._stair_flight`, `spiral_steps`):
   a riser at each tread's start and the last tread flush with the floor below, so the lid meets both floors' ceilings
   with no lintel. Step 126's foot lintel stood right over the last riser, and the gate's walk read the floor below's
   ceiling at the tread's edge, a riser short (252 of 269 stairs walked down in the 240-build sweep). An Owns widening
   into `generators/geometry.py`'s `_stair_flight` and `spiral_steps`.
4. **The spiral draw counts the overlap's spirals** (task 1, P-2-51, `SPIRAL_DRAW`): (share - overlap) / ((1 - overlap)
   × fits), `SPIRAL_OVERLAP` 20 of 519 dry stairs and `SPIRAL_FITS` 31 of 47 draws, measured on step 118's 240 builds at
   `3206b2a`: 4.96 % of the stairs the overlap leaves.

## Follow-ups

- **The spiral draw's two shares are measured on dungeon graph builds alone** (`SPIRAL_OVERLAP`, `SPIRAL_FITS`, step
  118's 240): outdoor dungeons and classic layouts may overlap more or less, so their spirals may sit off 7 %; the sweep
  after task 1 came out at 7.7 % (the draw fell on 6.2 % of the rest where it should 5 %).
- **A hand-count stair walked down still has a riser less headroom** over each tread's end (its ceiling follows the
  pitch line through each tread's start), and the gate still allows it; only planned stairs are asked the full height.
