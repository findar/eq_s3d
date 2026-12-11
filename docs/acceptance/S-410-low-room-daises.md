# Step 410: Low room daises

[Step 410](../pillars/P-5-look-and-feel/slices/S-410-low-room-daises/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-410-Req-1](../pillars/P-5-look-and-feel/slices/S-410-low-room-daises/requirements.md#s-410-req-1)
([P-5-313](../pillars/P-5-look-and-feel/OPEN.md#p-5-313)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-410-low-room-daises/cards/03-look.md)).

## What changed

A dais is a raised floor with steps up to it, against a room's wall. A dais always leaves a body
and a half of room over your head. In a low room (about two and a half bodies tall) the roof
drops a little toward the walls. The dais used to look at the roof in a wide square around it,
so it saw the low roof right at the wall and gave up, even when the roof over the dais itself
was high enough.

Now the dais looks only at the roof over itself, plus an arm's reach around it. So more low rooms
keep their dais, and the roof over every dais still leaves a body and a half of room.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 410.1 A low hewn room's dais (seed 3)

Go to **room_9**, a low hewn room. Before this step it had no dais. Now a low dais stands
against its east wall, with its steps on the west side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&finish=5&seed=3&generate=1&focus=room_9)

- [ ] **[MUST]** Is there a dais against room_9's east wall?
- [ ] **[MUST]** Can you walk up its steps onto the top and back down without getting stuck?
- [ ] **[MUST]** Standing anywhere on its top, is your head clear of the roof?
- [ ] **[MUST]** Can you still walk round it from door to door?
- [ ] **[SHOULD]** Does it look like it belongs, low and wide, not squeezed under the roof?

## 410.2 Another low hewn room (seed 10)

Go to **room_6**, another low hewn room that had no dais before. Its dais stands against its
north wall, with its steps on the south side.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&finish=5&seed=10&generate=1&focus=room_6)

- [ ] **[MUST]** Is there a dais against room_6's north wall?
- [ ] **[MUST]** Can you walk up onto its top without your head going into the roof?
- [ ] **[MUST]** Do the doors and the way through the room stay clear?

## Known, not this step

- A low rough (cave) room still loses its dais more often than a tall one: its floor rises and
  its roof falls over much of the room, not only at the walls, so often no spot by a wall has a
  body and a half of room over a dais.

<details>
<summary>Reference</summary>

- The change: `_over` in [`generators/room_layouts.py`](../../generators/room_layouts.py), used
  by `_dais`. It reads the floor's rise and the roof's fall exactly as the mesh draws them (each
  Cell a fan from its centre), over the dais's box grown by a player's reach (`BODY_RADIUS`,
  2 u). Before, `_local_lift` and `_local_drop` took the highest outline vertex within 16 u of
  the box, which took in the wall. `_local_drop` is gone; `_local_lift` still sets a solid's top.
- The look rooms as the controls build them (finish 5, moderate, 12 rooms): seed 3 room_9, 15 u
  tall, no dais before, a 3.34 u dais after; seed 10 room_6, 15 u, none before, 3.26 u after.
  Both builds pass the gate first try.
- Over seeds 1-20 (moderate, 12 rooms, features normal), rooms that ask a dais, low (15-18 u)
  against taller (25.5-36 u), before, then after: rough 9/26 to 17/26 low (taller 26/29 both),
  hewn 20/26 to 23/26 (taller 27/29 both), built 24/26 both (taller 27/29 both). The least head
  room over any dais's top: 8.73 u (1.45 bodies, under the 1.5 asked) before, 9.00 u (1.50)
  after. Every draw passed the gate first try, before and after.

</details>
