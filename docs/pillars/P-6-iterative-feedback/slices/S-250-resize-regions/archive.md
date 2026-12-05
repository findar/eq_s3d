# Archive — S-250 Resize regions

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A resize carries each room's regions (`_carry`, `_reseat`): a flood fitted to the new size at its water line, other regions scaled in place, a water column following its stairwell, a lava pool placed again; a pool with no place refuses the resize | `6a29dcf4`, `266c492f` |

## Decisions

1. **Resize regions is step 250** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A resize carries the room's regions after the clamp, not in it** (task 1, `resize._carry`): a flood is fitted to the new plan (its water line kept), any other region keeps its place in the room's box, a water column's region follows its stairwell (`layout.move_shaft_regions`), and a lava pool is seated again (`semantics.place_lava`) in the room, in every room whose doors moved and under any pit the size now reaches. The pool needs the new Outline, so the rooms are dressed, the pools seated with the room's Features cleared, then dressed again, as the build orders it.
3. **A pool with no place left refuses the resize; it doesn't clamp it** (task 1): a bisection try draws no walls, so it can't seat a pool. Lava forge seed 1 room_4 narrowed 25% is refused that way; a taller or lower room seats the very pool it had.

## Follow-ups

- A narrow whose lava pool no longer fits could clamp to the largest size that still seats it, rather than being refused.
