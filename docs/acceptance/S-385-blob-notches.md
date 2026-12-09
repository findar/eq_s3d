# Step 385: Blob notches

[Step 385](../pillars/P-5-look-and-feel/slices/S-385-blob-notches/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-385-Req-1](../pillars/P-5-look-and-feel/slices/S-385-blob-notches/requirements.md#s-385-req-1). It
comes from [step 383](S-383-grid-notches.md), which kept the cut corners of square-cell rooms but
left two round-cell rooms as a plain box ([P-5-259](../pillars/P-5-look-and-feel/OPEN.md#p-5-259)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-385-blob-notches/cards/03-look.md)).

## What changed

A round-cell room gets its round shape by leaving out cells at its corners. Step 355 made the
floor round a door take whole cells, so a small round room with a door on each side lost every
corner cell and drew as a plain box. Now a corner cell that a door's floor reaches is cut at a
slant, and the slant stops just short of that floor. The room keeps cut corners, and every door
still opens in a flat stretch of wall.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 385.1 room_5 (seed 2010)

Go to **room_5**, a round room with a door in the middle of each of its four walls. Look at each
corner of the room from its middle, then at each door from inside the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2010&generate=1&focus=room_5)

- [ ] **[MUST]** Does room_5 keep its shape by its four doors, with cut corners, not four square
      ones like a plain box?
- [ ] **[MUST]** Does every door open straight into the room, with no narrow, tall arm of the
      room between the door and the room?
- [ ] **[MUST]** Is every door in a flat stretch of wall, with no lip or step in the wall beside it?
- [ ] **[MUST]** Can you walk out of every door of room_5 and back without getting stuck?
- [ ] **[SHOULD]** Do the cut corners look like part of a rough room, not bites a door took?

## 385.2 room_2 (seed 39)

Go to **room_2**, a small round room with a door on each side. Look at its corners and its doors
from inside.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=39&generate=1&focus=room_2)

- [ ] **[MUST]** Does room_2 keep cut corners, not square ones like a plain box?
- [ ] **[MUST]** Is each door in a flat stretch of wall, with no thin arm of floor and no lip
      beside it?
- [ ] **[MUST]** Can you walk through all four doors and back without getting stuck?

## Known, not this step

- The cut corners are straight slants. With a door near each corner they are small, since each
  stops 1 step short of the door's floor; where that leaves one under a body wide, the corner
  stays square.
- Some other round rooms changed shape too, since their corner cells were cut the same way.
  Lips beside doors went down overall (see the Reference).

<details>
<summary>Reference</summary>

Task 1: `outline._voronoi_corners` cuts each Box-corner voronoi Cell that the Core, a Throat or
a door collar reaches into: a 45 degree triangle on the shorter of the Cell's legs along the
Box's sides, its slant moved toward the corner until it stands `FACET_CLEAR` (1 u) off them all
(`_corner_reach`, the step 355 and 383 rule); a leg under `LINK_MIN` (4 u) leaves the Cell
whole. A Cell none of them reaches is drawn as before. The cut's three corners are kept still by
the wall wander, so the wall doesn't step in just past a door's collar.

"Strip" and "lip" are measured as in [step 355](S-355-door-shape.md). Before is `1d8ab1d6` (the
branch's base), after is `0c5c63f8`. Step 355's sweep: raced graph 12 rooms (fortress:giant,
warren:goblin, intrusion) seeds 2001-2010 moderate and 2009 dramatic, and graph moderate 12
rooms seeds 1-40: 1066 doors in 490 shaped rooms.

| | Before | After |
|---|---|---|
| Shaped rooms filled whole (a plain box) | 2 (voronoi) | 0 |
| Doors with a strip | 0 | 0 |
| Doors with a lip beside them | 188 | 116 (84 lose one, 12 gain one) |
| 2010 room_5, floor over Box | 1.000 | 0.971 |
| 39 room_2, floor over Box | 1.000 | 0.934 |
| Hewn W11 axis / F9 raised (tests' seeds) | 0.662 / 0.098 | 0.662 / 0.098 |

The 12 doors that gain a lip are in rooms whose random draws moved (each cut adds a Cell); a
control that shifts the same rooms' draws by one, cutting nothing, gains 22 and loses 25.

</details>
