# Step 386: Door lips

[Step 386](../pillars/P-5-look-and-feel/slices/S-386-door-lips/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-386-Req-1](../pillars/P-5-look-and-feel/slices/S-386-door-lips/requirements.md#s-386-req-1). It
comes from [step 385](S-385-blob-notches.md), which still left a lip beside some doors
([P-5-261](../pillars/P-5-look-and-feel/OPEN.md#p-5-261)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-386-door-lips/cards/03-look.md)).

## What changed

A rough room's walls wander: each wall point moves in a little, so no wall is a straight box
side. A point just past a door could move in too, and then the wall bent in right beside the
door, a lip. Now the wall stays straight along the door's wall for a door's width on each side
of the door, then wanders as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 386.1 room_9 (seed 2002)

Go to **room_9**, a rough room with doors on its east and south walls. Stand inside the room by
each door and look along the wall to each side of it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_9)

- [ ] **[MUST]** Does the wall run on straight from each door's edge, with no lip or step in it
      beside the door?
- [ ] **[MUST]** Does the wall still wander farther from the doors, not a straight box side all round?
- [ ] **[MUST]** Can you walk out of every door of room_9 and back without getting stuck?

## 386.2 room_7 (seed 2002)

Go to **room_7**, a rough room with a door in its north wall. Look along the wall each side of it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_7)

- [ ] **[MUST]** Does the north wall run on straight from the door's edges, with no lip beside it?
- [ ] **[SHOULD]** Does the room still look rough, not like a box with a door cut in it?

## 386.3 room_1 (seed 2009, dramatic)

Go to **room_1**, step 355's room with six doors. It is a square-cell room, whose walls don't
wander, so this step should leave it as it was. Look at each door from inside the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Is every door in a flat stretch of wall, with no lip and no thin arm of floor
      beside it?
- [ ] **[MUST]** Can you walk through every door of room_1 and back without getting stuck?

## Known, not this step

- A hewn room's cut corner can still slant in beside a door. That is the corner's own shape,
  not the wander (13 doors in the sweep below; hewn walls don't wander).
- Rough rooms with doors on most of their sides now have more straight wall than before.

<details>
<summary>Reference</summary>

Task 1: `outline.draw_outline` keeps still, in the wander, every wall point on a door's side of
the Box within `DOOR_RUN` (18 u, a door's width) of either end of the door (`_door_runs`, a
`SNAP`-thick rect added to the wander's keep-still list, like step 385's corner pins). No vertex
is added. Only rough (voronoi) walls wander, so only rough rooms move.

"Strip" and "lip" are measured as in [step 355](S-355-door-shape.md). Before is `558c713a` (the
branch's base), after is task 1's commit. Step 355's sweep: raced graph 12 rooms (fortress:giant,
warren:goblin, intrusion) seeds 2001-2010 moderate and 2009 dramatic, and graph moderate 12
rooms seeds 1-40: 1066 doors in 490 shaped rooms.

| | Before | After |
|---|---|---|
| Doors with a lip beside them | 116 (103 rough, 13 hewn) | 13 (hewn) |
| Doors with a strip | 0 | 0 |
| Shaped rooms filled whole (a plain box) | 0 | 0 |
| Doors with a lip, wander turned off | 13 | 13 (the same doors) |
| Hewn W11 axis / F9 raised (tests' seeds) | 0.662 / 0.098 | 0.662 / 0.098 |

How far the hold reaches, against lips: 0 u 116, 6 u (the collar) 112, 10 u 67, 16 u 16,
18 u 13, 22 u 13; holding only the first wall point past the collar, 29.

The 13 left: 2002 room_11 E, 2006 room_11 N, and graph seeds 4 room_11 S, 15 room_6 W, 16 room_8
E, 17 room_9 S, 19 room_4 E, 23 room_4 W, 26 room_0 W, 30 room_6 E, 33 room_2 E, 36 room_7 S,
40 room_11 S.

</details>
