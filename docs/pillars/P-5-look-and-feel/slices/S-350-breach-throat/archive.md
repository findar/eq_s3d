# Archive — S-350 Breach throat

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Breach throat is step 350** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The room's floor reaches its wall at a breach; the door doesn't move** (task 1): `draw_outline` takes the room's breach doors (`wall_styles.breach_doors`, where `breach_rim_end` stands the rim) and keeps a collar of floor along each (`BREACH_COLLAR` 6 u past each end, 6 u deep, a forced rect but not a Throat), so the wall stays on the door's plane beside the hole (no brick corner wedge, P-5-201). A grown room scores its Cells by the nearer of its shape's centre and the door's middle; a facet room keeps a cut corner the collar falls in. Nothing in layout.py or geometry.py changed, and a room with no breach draws exactly as before.

## Follow-ups

- An ordinary (non-breach) door can still meet its room through a door-wide, room-tall Throat where the room's floor doesn't reach its wall (2009 dramatic room_1's N door, x -98 to -80); not the user's complaint, so left as it was.
- Not seen in 3D by the worker: both acceptance rooms are measured only (strip and wall-beside counts, the walk gate).
