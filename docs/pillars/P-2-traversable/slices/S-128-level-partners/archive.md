# Archive — S-128 Level partners

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Rooms tied by an in-Level `level` relation share one sink or raise in a stacked build, the first reached carrying it; step 124's measure 342 to 352 of 566 kept, graph only, none lost | `9f122e11` |

## Decisions

1. **Level partners is step 128** (the user, 2026-12-02: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **'level' partners share one bias** (task 1). Rooms joined by an in-Level `level` relation share the group's strongest sink or raise; the first partner reached carries it like a free room (a stair room tied only by `level` is free now), the rest take its floor and walk. The entrance's partners keep the entrance's floor; a room tied by an in-Level `above` / `below` keeps its floor as built. Measure (step 124's, 14 rooms): graph moderate 91/144 to 98/144, graph dramatic 90/136 to 93/136, classic unchanged; no goldens moved.

## Follow-ups

- A `level` group's first partner reached over a short ramp is held by its grade cap, and the group shares that floor: ogre 12-room seed 4's battle_arena room_7 stays level with room_6 but shows no sink. Placing the group where every member's reaching edge allows the bias would keep more.
- The entrance's `level` partners keep the entrance's floor (the Z reference), so a sink among them never shows (measure seed 11 moderate graph, room_7).
- A `level` group holding both a sink and a raise keeps only the stronger.
