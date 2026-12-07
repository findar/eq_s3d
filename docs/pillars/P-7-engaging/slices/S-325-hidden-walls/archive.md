# Archive — S-325 Hidden walls

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Survey of 120 passable panels in 25 zones (50 drawn on one side; Plane of Mischief's passable faces on solid ones) and a design: hidden walls on District links, climax and treasure ways and loop shortcuts, one-way over drops | `d8067dbc`, `6b0599a6`, `feb87e98` |

## Decisions

1. **Hidden walls is step 325** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A hidden wall is a doorway-sized panel on a corridor's room end, `CorridorSpec.hidden` (`end`, `way`)** (task 1):
   stock's 120 walkable panels in 30 zones are p50 14 x 15 u in the wall's own texture; first choice a secret
   dead-end room, then a loop shortcut, a second way to the climax, a non-Threshold District link. Never the only way
   to a key, the climax or a zone line; the sidecar records a secret room's panel as an advisory `hidden` gate.
3. **One way is built over a drop or drawn from one side; the coincident pair waits on a client check** (task 1, on
   the user's "the other thing about hidden walls is they can be one way"): 50 of stock's 120 are drawn one side only;
   Plane of Mischief's 5 pair a passable face with a solid one on the same corners. A one-way panel joins
   `gate_oneway` with the drops and must keep the directed graph strongly connected. This design does not close
   P-7-5 by itself; the build that lands panels over drops would.

## Follow-ups

- The build: hidden walls in layouts, geometry, `rof2check` (`hidden_` materials may be passable), maps and
  sidecar, as the [design](design.md#6-files-a-build-would-change) lists.
- A client check on the local EQEmu server: walk at Plane of Mischief's `INTWAL1ARC` panels (a passable face on a
  solid one) from both sides, and at a one-side-drawn panel (High Keep), to learn whether the RoF2 client collides
  with a face from one side only, and which.
- The survey's "way round under 3x" class (40 of 120) is unchecked: the floor raster may step round a thin jamb.
  Look at a few (Mistmoore, High Keep) in 3D before reading them as second openings.
