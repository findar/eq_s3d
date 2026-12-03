# Archive — S-148 POI way in

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A POI's way in is the door nearest it, not the doors' mean (`_door_xy`) | `93a0d59d` |

## Decisions

1. **POI way in is step 148** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A POI's way in is the door nearest it** (task 1): `_door_xy((px, py))` takes the middle of one door's
   reached clear floor, the door nearest the POI (first in the context's order on a tie). The RoomContext
   carries no room graph, so which door the entrance side comes in by isn't known to decor. `far_end` (no POI)
   keeps the doors' mean.
3. **Owns widened to `tests/test_decor_builds.py`** (task 1) to recapture the TOMB golden, as step 145 did.

## Follow-ups

- **Decor doesn't know which door the entrance side comes in by.** The RoomContext has no room graph, so a POI's
  way in is the door nearest it; temple_altar_on_spine's altar is about 24 u from both its E and W
  doors, so the side there is a tie-break. Recording each door's graph depth (toward the entrance) in the
  context would make it the real way in.
