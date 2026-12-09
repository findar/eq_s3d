# Step 355: Door shape

[Step 355](../pillars/P-5-look-and-feel/slices/S-355-door-shape/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-355-Req-1](../pillars/P-5-look-and-feel/slices/S-355-door-shape/requirements.md#s-355-req-1). It
comes from your look at [step 350](S-350-breach-throat.md): "the focus shows 2 connections, one
still has the problem with the thin giant strip connecting room 1 and room 11. there is another
issue where the connection between room 1 and 4 seems to cause a lip in the giant room which i
would not expect. a connection shouldn't modify the box shape of a room." Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-355-door-shape/cards/03-look.md)).

## What changed

Every door now meets its room at the room's own wall, the way the goblin holes did after step
350. Before, a door could reach the room only through a narrow arm, as wide as the door and as
tall as the room. Now the room's floor grows out to the wall around every door, and the wall runs
on flat for a few steps either side of it.

A door near a corner also no longer leaves a thin step in the room's side wall. Before, the wall
next to such a door stood 2 steps further in than the wall beside the next door along, so it
looked like a lip running down the wall.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 355.1 The giants' hall, room_1 (seed 2009, dramatic)

Go to the giants' room **room_1**. Look at its north door, the one to **room_11**, from inside the
room. Then walk along the west wall, past the small door to **room_4**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Does the door to room_11 open straight into the room, with no narrow, giant-tall
      arm of the room between the door and the room?
- [ ] **[MUST]** Is that door in a stretch of the room's wall, with wall on both sides of it?
- [ ] **[MUST]** Is the west wall flat past the door to room_4, with no lip or step in it?
- [ ] **[MUST]** Can you walk out of every door of room_1 and back without getting stuck?
- [ ] **[SHOULD]** Does room_1 still look like a giants' hall, not a plain box?

## 355.2 The way from room_1 to room_4 (seed 2002)

Walk from the giants' room **room_1** down the corridor (corr_8) to the goblins' room
**room_4**, and look at where it comes into room_4 from inside that room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_4)

- [ ] **[MUST]** Does the corridor come straight into room_4, through a door in its wall, with no
      narrow arm of floor between the door and the room?
- [ ] **[MUST]** Does room_4's north wall look like one wall, with no notch between its two doors?
- [ ] **[MUST]** Can you walk from room_1 to room_4 and back without getting stuck?
- [ ] **[SHOULD]** Does the way between the two rooms look sensible now?

## Known, not this step

- A room with doors on most of its sides can now fill its whole box, like a plain room, where
  before it kept a notch with a narrow arm to a door. Tell the lead if a room you liked lost its
  shape.
- A room's wall still wanders near a cave door; only the stretch right beside the door stays flat.
- Only the room side of a door changed. The corridor itself, and any frame or step where a
  giants' room meets a goblins' passage, are as they were. If the way from room_1 to room_4 still
  looks wrong, tell the lead what you see.

<details>
<summary>Reference</summary>

Task 1: `outline.draw_outline`, for every door (step 350's breach rule, now general):

- a collar of floor (`DOOR_COLLAR`, 6 u past each end of the door and 6 u deep) is kept, so the
  wall stays on the door's plane beside it;
- a Cell the Core, a Throat or a collar reaches into is floor whole, so no door-wide strip, nub or
  notch is left of it; a facet room keeps a cut corner any of them reaches;
- Cells score by the nearer of the shape's centre and any door's way to the Core, and a Cell
  joins growth whole, so no strips of a Cell are left standing as wall fins;
- a strip under a body (4 u) between a Throat's side and the Box's side is floor too.

"Strip" is how many u of depth, from the wall to half the room's Box, the floor round a door's
middle is no wider than the door plus 1 u. "Lip" is a step of 0.3 u to 4 u in how far the wall
stands in from the Box's side, flat on both sides of it. Before is `e6b0b2de` (the branch's
base), after is the branch head. Raced graph 12 rooms (fortress:giant, warren:goblin,
intrusion) seeds 2001-2010 moderate and 2009 dramatic, and graph moderate 12 rooms seeds 1-40:
1066 doors in 490 shaped rooms.

| | Before | After |
|---|---|---|
| Doors with a strip | 257 (111 of 10 u or more, longest 134 u) | 0 |
| Lips | 108 (grid 32, voronoi 73, facet 3) | 0 |
| 2009 dramatic room_1, N door (to room_11) | 67 u strip, 104.5 u tall | 0 |
| 2009 dramatic room_1, W wall by the door to room_4 | 2 u lip | none |
| 2002 room_4, N doors | 3.5 u and 3 u strips | 0 |
| Shaped rooms filled whole (a plain box) | 0 | 40 (grid 31, facet 9) |
| Floor over Box, grid / facet / voronoi (median, graph) | 0.887 / 0.883 / 0.750 | 0.911 / 0.919 / 0.821 |
| Walk gate | 12 of 12 rooms, corridors pass, all 51 builds | the same |



</details>
