# Archive — S-134 Level groups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A level group enters over a stair before a ramp, and the entrance's group takes its sink: step 124's measure 352 to 358 of 566, members with a sink keeping it 22 of 24 | `46fc04ca`, `81642603` |

## Decisions

1. **Level groups is step 134** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A level group enters over a stair before a ramp** (task 1). A ramp `any` edge into a group not yet placed waits while another member is unreached, so a stair places the group with its full bias and the waiting member takes its floor; with only ramps, the longest. The rule doesn't read the bias, so a sink-zeroed build walks the same tree. The entrance's group takes its bias at the entrance, which stays the Z reference. Measure (step 124's, 14 rooms, gate on): 352/566 to 358/566 (graph moderate 98 to 103, graph dramatic 93 to 94, classic unchanged), level-group members with a sink keeping it 17/24 after the stair rule alone, 22/24 with the entrance rule, gate 0 failures, relations broken 0, no build lost a kept room; no goldens moved.

## Follow-ups

- A sink whose unbiased walk sits at its Level band's floor has no room: ogre 12-room seed 4's battle_arena (room_7) now takes the group's floor from its stair but the walk is -13.31 in a -14 band, so it sinks 0.69, not 7.5.
- A level group reached only through a throat (cap 0) keeps the throat's floor: measure seed 13 moderate graph, rooms 10 and 11 (dead-end pairs off room_9).
- A `level` group holding both a sink and a raise keeps only the stronger: one shared floor can't show both (none in the measure).
