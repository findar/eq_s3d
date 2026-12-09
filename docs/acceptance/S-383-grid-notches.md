# Step 383: Grid notches

[Step 383](../pillars/P-5-look-and-feel/slices/S-383-grid-notches/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-383-Req-1](../pillars/P-5-look-and-feel/slices/S-383-grid-notches/requirements.md#s-383-req-1). It
comes from [step 355](S-355-door-shape.md), which stopped doors from making thin strips and lips
but left some square-cell rooms as a plain box ([P-5-246](../pillars/P-5-look-and-feel/OPEN.md#p-5-246)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-383-grid-notches/cards/03-look.md)).

## What changed

A room made of square cells gets its shape by leaving out cut corners. Step 355 made the floor
round a door take whole cells, so a room with doors near most of its corners lost every cut
corner and drew as a plain box. Now a cut corner that a door's floor reaches moves back toward the
room's corner, to stop just short of that floor. The room keeps its cut corners, a little smaller
by its doors, and every door still opens in a flat stretch of wall.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 383.1 The giants' hall, room_1 (seed 2009, dramatic)

Go to the giants' room **room_1**, the big room with six doors. Look at each corner of the room
from its middle, then at each door from inside the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Does room_1 keep a cut corner (the northwest one), not four square ones like a
      plain box? Its other three corners have a door right at them, so they stay square.
- [ ] **[MUST]** Does every door open straight into the room, with no narrow, giant-tall arm of
      the room between the door and the room?
- [ ] **[MUST]** Is every door in a flat stretch of wall, with no lip or step in the wall beside it?
- [ ] **[MUST]** Can you walk out of every door of room_1 and back without getting stuck?
- [ ] **[SHOULD]** Does a cut corner next to a door look like part of the room, not a bite the
      door took?

## 383.2 room_0 (seed 2002)

Go to **room_0**, a square-cell room with two doors. Look at its corners and its doors from inside.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_0)

- [ ] **[MUST]** Does room_0 keep its cut corners, including the ones near its doors?
- [ ] **[MUST]** Is each door in a flat stretch of wall, with no thin arm of floor and no lip
      beside it?
- [ ] **[MUST]** Can you walk through both doors and back without getting stuck?

## Known, not this step

- Only square-cell rooms changed. A round-cell room with doors on all four sides can still fill
  its box.
- A cut corner by a door is smaller than the others: it stops 1 step short of the door's floor.
  Where that leaves it under a body wide, the corner stays square.

<details>
<summary>Reference</summary>

Task 1: `outline._grid_cells` takes the Core, Throats and door collars. A corner Cell's outer
triangle that any of them reaches into is cut again, its slant moved toward the Box's corner
until it stands `FACET_CLEAR` (1 u) off them all (the step 355 rule for a facet room's corner,
`_corner_reach`); where either leg falls under `LINK_MIN` (4 u) the Cell stays whole. A triangle
none of them reaches is drawn as before.

"Strip" and "lip" are measured as in [step 355](S-355-door-shape.md): a strip is a depth from a
door's wall at which the floor round its middle is no wider than the door plus 1 u; a lip is
floor 2.5 u in from the Box's side with none 0.5 u in, along 4 u or more of the wall within 22 u
of a door. Before is `401c3263` (the branch's base), after is `fef6c4b5`. Step 355's sweep:
raced graph 12 rooms (fortress:giant, warren:goblin, intrusion) seeds 2001-2010 moderate and 2009
dramatic, and graph moderate 12 rooms seeds 1-40: 1066 doors in 490 shaped rooms.

| | Before | After |
|---|---|---|
| Shaped rooms filled whole (a plain box) | 32 (grid 30, voronoi 2) | 2 (voronoi) |
| Doors with a strip | 0 | 0 |
| Doors with a lip beside them | 188 | 188 (the same doors) |
| 2009 dramatic room_1, floor over Box | 1.000 | 0.949 |
| 2002 room_0, floor over Box | 0.944 | 0.888 |
| Hewn W11 axis / F9 raised (tests' seeds) | 0.662 / 0.098 | 0.662 / 0.098 |

</details>
