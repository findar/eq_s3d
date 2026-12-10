# Step 389: Intruder links

[Step 389](../pillars/P-7-engaging/slices/S-389-intruder-links/tasks.md) is part of
[P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md), for
[S-389-Req-1](../pillars/P-7-engaging/slices/S-389-intruder-links/requirements.md#s-389-req-1) and
[S-389-Req-2](../pillars/P-7-engaging/slices/S-389-intruder-links/requirements.md#s-389-req-2). It
comes from your look at [step 355](S-355-door-shape.md): "the corridor uses the style of room 1.
would expect room 4's style to be all the way" and, of seed 2009, "still see the strip"
([P-7-168](../pillars/P-7-engaging/OPEN.md#p-7-168)). Waiting on your look
([task 3](../pillars/P-7-engaging/slices/S-389-intruder-links/cards/03-look.md)).

## What changed

A way between the giants and the goblins is now the goblins' way from end to end. Before, the one
main way between the two (the Threshold) was built in the giants' style: their stone floor and
brick walls at goblin size, with a giants' door frame partway along, or their rock. Now it is a
goblin hole like the others: dirt floor and rough rock walls all the way, broken into the giants'
room at its wall. The other goblin holes were already like that and stay so.

The thin strip in seed 2009's room_1 was not found in the room any more: its floor reaches its
wall at every door. Two of its goblin holes sit 2 steps from a corner of the room, so the
room's tall wall runs straight on beside the hole. That may be what you saw; it is not changed
here (see "Known, not this step").

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 389.1 The way from room_1 to room_4 (seed 2002)

Go to the goblins' room **room_4**. Walk up the corridor (corr_8) to the giants' room **room_1**
and back.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_4)

- [ ] **[MUST]** Is the corridor dirt floor and rough rock walls, like room_4, all the way to
      room_1?
- [ ] **[MUST]** Is there no giants' door frame or stone floor anywhere along it?
- [ ] **[MUST]** Does it break into room_1 through a rough hole in the giants' wall?
- [ ] **[MUST]** Can you walk from room_4 to room_1 and back without getting stuck?

## 389.2 The goblin holes of room_1 (seed 2009, dramatic)

Go to the giants' room **room_1**. Look at each small goblin hole: the north one (to room_11),
the east one (to room_7) and the west one (to room_4). Look into each from inside the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Is every goblin way out of room_1 dirt and rough rock all the way, the west one
      to room_4 included?
- [ ] **[MUST]** Does each hole open straight into the room, with no narrow, giant-tall strip of
      floor or wall between the hole and the room?
- [ ] **[MUST]** Can you walk out of each goblin hole and back without getting stuck?
- [ ] **[SHOULD]** If you still see a strip, is it the north or east hole, where the hole sits
      right in the room's corner? Tell the lead which hole.

## Known, not this step

- The north and east goblin holes of seed 2009's room_1 sit 2 steps from a corner of the room,
  so one side of the hole is the room's own wall running straight on. 11 of the 31 goblin holes
  into giant rooms in the sweep below sit like that. Where a door goes on a wall is the layout's
  choice, not this step's.
- The holes' look changed, not their place or size.

<details>
<summary>Reference</summary>

Task 1: `transitions.breach_hosts` takes a Threshold between two races of different sizes as a
breach too, its host the larger race's room; `transitions.smaller_end` names the smaller
race's room of any such link, and `draw_transitions` gives the link that room's look, break,
ground, rock and roof (a frame stands at the larger room's door, never a seam);
`layout._match_corridors_to_rooms` takes the smaller race's room's look first.

Raced graph 12 rooms (fortress:giant, warren:goblin, intrusion), seeds 2001-2010 moderate and
2009 dramatic: 31 links between the two races. "Larger race's style" is a link whose floor,
wall, frame or far side wears the fortress set, or a seam partway along it.

| | Before | After |
|---|---|---|
| Links in the larger race's style | 11 of 31 (10 Thresholds, 1 breach that fell to a seam) | 0 |
| 2002 corr_8 (room_1 to room_4) | Threshold: fortress floor and wall, a giant fortress frame, fortress rock past it | breach into room_1, warren rock all the way |
| 2009 dramatic corr_5 (room_1 to room_4, W) | Threshold: fortress rock | warren rock (its breach can't stand: none) |
| 2009 dramatic corr_11 (room_1 to room_7, E) | breach, warren rock | the same |
| 2009 dramatic corr_12 (room_1 to room_11, N) | warren rock (its breach can't stand: none) | the same |
| Goblin doors into giant rooms 2 u from a corner | 11 of 31 | the same |

Seed 2009 dramatic room_1: its outline fills its Box but a cut NW corner; the floor reaches the
wall at all six doors; no goblin floor within 100 u of it has headroom over 20 u but the pit
shafts; the breach dirt fades only round its N and E holes.

</details>
