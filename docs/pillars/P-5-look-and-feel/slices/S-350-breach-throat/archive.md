# Archive — S-350 Breach throat

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Close the throat: A breach meets the room's real wall, no door-wide throat; Recapture cave_graph and outdoor_cave room recordings | `dbbff6e4`, `a41e268e` |
| 2 | Acceptance section: Acceptance section for the breach throat | `b2d14953` |
| 3 | The look: dropped 2026-12-21: replaced by step 393, passed | — |

## Decisions

1. **Breach throat is step 350**. Opened from open items whose files no step in flight owns.

2. **The room's floor reaches its wall at a breach; the door doesn't move** (task 1): `draw_outline` takes the room's breach doors (`wall_styles.breach_doors`, where `breach_rim_end` stands the rim) and keeps a collar of floor along each (`BREACH_COLLAR` 6 u past each end, 6 u deep, a forced rect but not a Throat), so the wall stays on the door's plane beside the hole (no brick corner wedge, P-5-201). A grown room scores its Cells by the nearer of its shape's centre and the door's middle; a facet room keeps a cut corner the collar falls in. Nothing in layout.py or geometry.py changed, and a room with no breach draws exactly as before.

## Follow-ups

- An ordinary (non-breach) door can still meet its room through a door-wide, room-tall Throat where the room's floor doesn't reach its wall (2009 dramatic room_1's N door, x -98 to -80); not the user's complaint, so left as it was.

## Notes

- Not seen in 3D by the worker when it landed: both acceptance rooms were measured only. Its look was replaced by step 393's,
  which passed, so nothing is filed (2026-12-23).
