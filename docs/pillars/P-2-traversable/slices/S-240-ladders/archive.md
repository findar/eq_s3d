# Archive — S-240 Ladders

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `scripts/ladder_survey.py`: stock ladders are climbed by the model's mark (`LADDERCALLBACK` in WLD, `OBJ_LADDER` in EQG), not a ramp: 231 climbable in 58 zones, rise p50 28 u, walk gap p50 26.8 u; design.md says how ours would be built and gated | `fe5dc8fd`, `d91bd199` |

## Decisions

1. **Ladders is step 240** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A ladder is a marked model, not collision** (task 1): stock's 231 climbed ladders stand against
   upright walls (walk gap p50 26.8 u, sloped cover 0), so the client climbs them by the mark
   (`LADDERCALLBACK` in `.s3d`, the name `OBJ_LADDER*` in `.eqg`). Ours: a procedural
   `obj_ladder_<race>.mod` with an invisible solid slab over its rungs, no ramp in the mesh, and the gate
   links its two floors by a ladder record (`find_climbs`), checked against the placed model (design.md).

## Follow-ups

- Build ladders (design.md): the model and slab, the layout's choice (share 52/606 of planned stairs,
  rise 14-45 u, never the only way to a climax or a lock's room), the ends (ledge or hatch), and the
  gate's `find_climbs` with its proof the model is placed.
- In-client check (human): a generated or hand-placed `OBJ_LADDER_*` model in a test zone on the local
  EQEmu server: does the RoF2 client climb it by name, does it need the slab, how far past the top does
  it carry the player. The climb is read from the files and the client dll, not seen.
- NPC paths: EQEmu's navmesh climbs only 14 stock ladders, by hand-made off-mesh links; writing a link
  per generated ladder with the zone (or keeping ladders off NPC routes) is open.
