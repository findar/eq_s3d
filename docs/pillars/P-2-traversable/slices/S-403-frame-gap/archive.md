# Archive — S-403 Frame gap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A room's floor edge at a door is the Box side to the bit (`outline._on_box`): home-theme walk rejects 3 of 200 to 0; room fixtures, topology goldens, the walls_mixed bytes and the tomb golden re-recorded | `3ad7a73b`, `1896f9c9`, `e4689db6`, `ecabc05a`, `d3b2af48` |

## Decisions

1. **Frame gap is step 403** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The one plane at a door is the Box side itself, not its rounding** (task 1):
   `outline._on_box`, the last step of `draw_outline`, puts every vertex within half a place
   of a Box side back on that side exactly. The corridor's end cut (`MeshBuilder._door_planes`),
   the door openings, the mouths and the exact-plane floor-join tests all already use
   `room.bounds`; the Outline was the only one rounding, so it gives way (step 401's
   corridor-side rounding broke about 50 of those joins). The Transition's line stays rounded
   to 3 decimals: it stands inside the corridor, never on the door plane, and with no gap left
   no sample of the gate's line can miss the floor.

## Follow-ups
