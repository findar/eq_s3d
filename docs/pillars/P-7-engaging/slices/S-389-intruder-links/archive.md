# Archive — S-389 Intruder links

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Intruder style on the link: A raced link is the smaller race's end to end; A spill fade's face lies in the room whose covers hold it | `0f42cd56`, `6d347a0a` |
| 2 | Acceptance section | `7f3fa207` |
| 3 | The look: dropped 2026-12-21: replaced by step 393 and open item P-7-175 | — |

## Decisions

1. **Intruder links is step 389**. Opened from open items whose files no step in flight owns.
2. **A link between two races of different sizes is the smaller race's, end to end** (task 1,
   `transitions.smaller_end`): in an intrusion zone a Threshold between them is a breach too and
   a breach's host is the larger race's room (else the lower District id, as before), so the
   smaller race is always the digger; elsewhere the link takes the smaller race's room's style,
   ground, rock and roof, a frame stands at the larger room's door in the link's rock, and no
   seam stands on it. `layout._match_corridors_to_rooms` takes the smaller race's look first.
3. **The host follows size, not District order** (task 1): where the plan made the bigger race
   the intruder (LAVA_FORTRESS: a zone-race lava forge and an intruding giant fortress), the
   breaches now run the other way, the forge's passages into the giants' rooms, with the
   forge's spill decor and dirt fade there. The user's rule ("any time you have a smaller race
   district attached to a larger one you would be expecting it to be because of an intrusion")
   read literally; the lead may want the plan's intruder kept where both races are named.

## Follow-ups

- Seed 2009 dramatic room_1's "strip" is not in the room's geometry (task 1): the floor reaches
  the wall at all six doors. Its N (corr_12) and E (corr_11) goblin doors sit 2 u from the
  room's corner, so the room's 104.5 u wall runs straight on beside the hole; 11 of 31 goblin
  doors into giant rooms over raced seeds 2001-2010 and 2009 dramatic sit so. If that is what
  the user saw, a door's place on its wall (layout's `_wall_point` and the route) is the fix.

## Notes

- Not seen in 3D by the worker when it landed: the links were read from the spec and the room from software renders of the
  built mesh. The owner looked on 2026-12-09 (389.1 passed; what failed is P-7-174 and P-7-175), so nothing more is filed.
