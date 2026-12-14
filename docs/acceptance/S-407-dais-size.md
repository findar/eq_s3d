# Step 407: Dais size

[Step 407](../pillars/P-5-look-and-feel/slices/S-407-dais-size/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-407-Req-1](../pillars/P-5-look-and-feel/slices/S-407-dais-size/requirements.md#s-407-req-1)
([P-5-308](../pillars/P-5-look-and-feel/OPEN.md#p-5-308)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-407-dais-size/cards/03-look.md)).

## What changed

A dais is a raised floor with steps up to it, at the far end of a room. In stock dungeons a dais
takes about a quarter of its room. Ours were often much smaller. A room with curved or uneven
walls has its walls inside the square box the room is drawn in, and the dais was laid against
that box, not the wall. When it didn't fit there, it shrank, so it ended up a tenth of the room.

Now the dais is laid against the room's own wall, on the side furthest from the doors that holds
it. It asks for a quarter of the room's floor, and it only gets smaller when no wall in the room
can hold it at full size. It still keeps clear of the doors and the way through the room, and a
low room still gets a lower dais.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 407.1 A hewn room's dais (seed 3)

Go to **room_10**, a big hewn room with curved walls and one way in, on its south side. Its dais
stands against its north wall, the side away from the door, with its steps facing the door. Before
this step a dais like it was a tenth of the room; now it is about a quarter.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&finish=5&seed=3&generate=1&focus=room_10)

- [ ] **[MUST]** Does the dais cover about a quarter of room_10's floor?
- [ ] **[MUST]** Does it stand against a wall away from the door, not out in the middle?
- [ ] **[MUST]** Can you walk up its steps onto the top and back down without getting stuck?
- [ ] **[MUST]** Can you still walk from the door round both sides of it?
- [ ] **[SHOULD]** Does it sit against the curved wall well, with no odd thin strip of floor
      behind it?

## 407.2 A built room's dais (seed 8)

Go to **room_4**, a built room with a shaped outline: an L with one corner cut off. Its dais
stands against its south wall, away from its doors on the north and west walls. **room_7** is a
plain square built room with a dais too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&finish=9&seed=8&generate=1&focus=room_4)

- [ ] **[MUST]** Is room_4's dais much bigger than a small platform, about a fifth to a quarter
      of the room?
- [ ] **[MUST]** Can you walk up the steps of each dais (room_4 and room_7) and onto its top?
- [ ] **[MUST]** Do the doors and the way through each room stay clear?
- [ ] **[SHOULD]** Is there still room to stand on each dais without your head touching the
      ceiling?

## Known, not this step

- A rough (cave) room's dais is still smaller, about an eighth to a sixth of the room: its walls
  wander so much that a full-size dais doesn't fit against any of them a body's width off the
  wall.
- A low room (about two and a half bodies tall) often gets a smaller dais or none: its roof falls
  toward the walls, and a dais keeps a body and a half of headroom (step 397).
- The room survey reads a dais as less raised floor than it covers, since its steps and the
  rising floor around it count differently.
- A room may raise both its long sides instead of one dais, with a sunken walkway between them
  ([step 427](S-427-sunken-aisle.md)). That is two daises in one room on purpose, not this step's
  dais.

<details>
<summary>Reference</summary>

- The change: `_dais` and `_dais_spots` in
  [`generators/room_layouts.py`](../../generators/room_layouts.py), with `DAIS_SCALES`,
  `DAIS_BACKED`, `DAIS_RUNS` and `DAIS_TRIES`. The dais asks `share` (0.25) of the room's floor
  cells, not its Box; each side's spots are boxes on clear floor (a wall's margin in, off the
  Spine) whose back edge meets the floor's own edge, the nearest the wall first.
- The look rooms as the controls build them (dais footprint as a share of the room's floor,
  before, then after): hewn seed 4 room_5 0.10 to 0.24 (west wall both); built seed 3 room_4
  0.10 to 0.20 (west), room_9 0.12 to 0.20, room_10 0.25 both.
- As built now (2026-12-14), seed 3 at finish 9 has daises only in rect rooms (room_2 0.09,
  room_5 0.16, room_9 0.20, room_10 0.25) and none in room_4, so 407.2 moved to seed 8, picked from
  seeds 1-8 for one dais in a built room of a shaped outline at about a fifth or more: room_4
  (an L, 156 x 151 u box, one corner cut, doors north corr_0 and west corr_7) has a 77 x 53 u dais
  against its south wall, 0.20 of its floor, steps on its north side; room_7 (156 u square, door
  south corr_4) has a 78 u square dais against its north wall, 0.25, steps on its south side.
  Both daises are 5.1 u high with 30.9 u to the ceiling above them (read in the glb).
- 407.1 re-picked on master c26b8aec (2026-12-14): seed 4's room_5 (hewn blob, 156 u square,
  one door on the west) now takes a sunken aisle ([step 427](S-427-sunken-aisle.md)): two raised
  sides, along its south wall (y 62.6 to 102.6, steps north) and its north wall (y 178.6 to
  218.6, steps south), 0.22 of the floor each, with a 76 u walkway between them from the west door.
  The same at seed 1 room_5 (0.13 each) and seed 7 room_4 (0.21 and 0.20), each a deep-end room
  (`kind:deep`, aisle odds 0.4) with its doors on its west wall. That is `room_layouts._aisle`
  (S-427-Req-1: "raised floor along both long sides"), which lays each side as a dais Feature, so
  it is intended, not a bug. 407.1 wants one dais against one wall, so it moved to seed 3, picked
  from seeds 1-20 at finish 5 for a hewn room with one dais at about a quarter: room_10 (hewn,
  blob, 156 u square box, 20792 u² of floor, `kind:deep`, one door, corr_4, on the south wall at
  x 64.6 to 82.6) has a 65 x 80 u dais (a hexagon, its back corners cut to the curve), x 44.6 to
  109.4, y 464.0 to 544.2, 4945 u², 0.24 of its floor, steps on its south side (the treads read
  in the glb at y 449 to 464), 10.5 u high with 17 u or more to the ceiling over its top. Its back
  stands 7 u from the outline's north edge in the middle, 11 u and 24 u toward its back corners,
  where the wall curves away; the floor there rises to the wall. The build validates. The other
  one-dais hewn rooms near a quarter (seed 5 room_3, seed 8 room_7, seed 12 room_5, seed 18
  room_4, seed 19 room_3 and room_5, seed 20 room_11, 0.24 each) also have one door each; the hewn rooms with two or more doors reach 0.21 at most.
- Over seeds 1-20 (moderate, 12 rooms, features normal), by wall style, the median dais as a
  share of its room's floor, before, then after: rough 0.11 to 0.16 (8 daises to 35), hewn 0.13
  to 0.19 (42 to 47), built 0.22 to 0.25 (45 to 51). Every draw passed the gate first try,
  before and after.

</details>
