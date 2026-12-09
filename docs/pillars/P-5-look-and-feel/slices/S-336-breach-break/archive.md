# Archive — S-336 Breach break

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A breach breaks its host's wall: ragged brick within the cut's ends, rock behind, the spill in the passage, no ledge round the hole, no band on giant tiles | `4f5064c3`, `6d4a1a0e`, `ea60f3fa`, `fb589300`, `0e3554ba`, `4443e271` |
| 2 | Acceptance: [step 336](../../../../acceptance/S-336-breach-break.md) | `3069cd21` |

## Decisions

1. **Breach break is step 336** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A breach's host wall is broken in a pass after every corridor** (`geometry.add_breach_break`, from `build_mesh`): the room's wall faces over the hole are clipped away and the brick re-laid on a ragged outline (`breach_outline`, `breach_backed`), goblin rock behind it (`_add_breach_rim`). It runs after `add_corridor` so the floor-join checks don't count the brick as corridor faces.
3. **The brick breaks back only over the hole's head, not past its sides**: `check_outline`'s open-seam test allows a one-sided edge on the door plane only within the door's span, so the brick stays within `c0..c1` across and breaks up to `BREACH_RIM_OVER` (6 u) over the head.
4. **The rubble spill lies in the tunnel only, in the passage's floor material**, sloped no steeper than 35° (`BREACH_SPILL_SLOPE`): in the room it broke the room's built-to-natural seam and far-door sill checks, and in the wall's material it read as wall on the passage floor (S-301's sill test).
5. **Brick stays inside the cut's ends, and none at a door end with no wall beside it** (`breach_backed` clamps to `c0..c1`; `_wall_beside`): brick backed off rock that barely came in stood past the end with open edges (the cave gate's "open seam" at seed 770923935), and at a door filling the end of a door-wide strip of floor a lip of brick stood as a thin post on its corner.
6. **No breach band on a floor of tiles wider than a band** (`covered._bands`, a giant's): the user at 331, "there should be no half giant tile". The band tests read their bands on an ogre fortress (`BANDED`, 38.1 u tiles, the largest a band lays whole, breached at every seed they read; a human one has no breach at 16 rooms, seed 2002) and assert the giants' fortress has none.
7. **A wall face that only meets the break's box is not clipped, and a corner within `BREACH_SNAP` (0.001 u) of a cut line is on it**: the room's wall is cut at the door's end to within a rounding, and clipping it there left slivers the walk surface read as an open seam (ogre fortress 16 rooms, sweep seed 3). Zero-area triangles are left out too.
8. **The outline's random walk reflects at its range's ends**, not clamps: a clamped walk stuck at the full drop and laid a level lintel. Its head's points stand a jag (`BREACH_JAG[0]`) in from each end, so the break by a corner is never a sliver of brick.
9. **No rubble foot lies on a breach's own line** (`_add_breach_spill`'s `line_u`): the walk gate holds every edge in that line to two faces, and a lump's foot has one.
10. **No face round a broken hole looks up as a ledge** (`breach_no_ledge`, `BREACH_LEDGE` 0.5): a side's lower point is moved out, never in, so the clear way and the brick's backing only grow. S-301's sill check reads a wall material facing up by a door's floor as a misplaced sill.

## Follow-ups

- **The giant-tall narrow passage between a goblin breach and the giant room** (the user at 331 and at 217, seeds 2002 and 2009): the host room's Outline keeps a door-wide Throat from its Box wall to its Core (`outline._door_throats`, drawn via `wall_styles.draw`), 87 u long at 2002 room_2 and 54 u at 2009 room_1, room-tall (74, 104.5 u). The fix belongs in `generators/outline.py` / `generators/wall_styles.py` (a breach door's room floor reaching its wall, or the door moved to the floor's real edge), outside this slice's Owns.
- `outdoor_dungeon._dungeon_mesh` calls `add_corridor` without the `add_breach_break` pass.
- Rubble in the room at the hole's foot: blocked by the room seam and sill checks; needs those checks to know a spill is a cause.
- Brick corner wedges over the head where the room's own wall turns off the door plane at the door's end (raced 2005 corr_11, 2010 corr_12; 2009 dramatic): at most 1 u wide and 3 u tall, against that wall. They go with the narrow-strip follow-up above.
