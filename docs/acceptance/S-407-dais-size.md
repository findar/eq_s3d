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

## 407.1 A hewn room's dais (seed 4)

Go to **room_5**, a hewn room with curved walls. Its dais stands against its west wall, the side
away from its doors. Before this step it was a tenth of the room; now it is about a quarter.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&finish=5&seed=4&generate=1&focus=room_5)

- [ ] **[MUST]** Does the dais cover about a quarter of room_5's floor?
- [ ] **[MUST]** Does it stand against a wall away from the doors, not out in the middle?
- [ ] **[MUST]** Can you walk up its steps onto the top and back down without getting stuck?
- [ ] **[MUST]** Can you still walk round it from door to door?
- [ ] **[SHOULD]** Does it sit against the curved wall well, with no odd thin strip of floor
      behind it?

## 407.2 A built room's dais (seed 3)

Go to **room_4**, a built room with a shaped outline. Its dais stands against its west wall.
**room_9** and **room_10** are plain square built rooms with a dais too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&finish=9&seed=3&generate=1&focus=room_4)

- [ ] **[MUST]** Is room_4's dais much bigger than a small platform, about a fifth to a quarter
      of the room?
- [ ] **[MUST]** Can you walk up the steps of each dais (room_4, room_9 and room_10) and onto
      its top?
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
- Over seeds 1-20 (moderate, 12 rooms, features normal), by wall style, the median dais as a
  share of its room's floor, before, then after: rough 0.11 to 0.16 (8 daises to 35), hewn 0.13
  to 0.19 (42 to 47), built 0.22 to 0.25 (45 to 51). Every draw passed the gate first try,
  before and after.

</details>
