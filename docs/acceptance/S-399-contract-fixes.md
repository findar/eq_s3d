# Step 399: Contract fixes

[Step 399](../pillars/P-5-look-and-feel/slices/S-399-contract-fixes/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-399-Req-1](../pillars/P-5-look-and-feel/slices/S-399-contract-fixes/requirements.md#s-399-req-1).
It fixes four kinds of mistake that [step 396](../pillars/P-5-look-and-feel/slices/S-396-shape-contract/tasks.md)'s
shape rules found in about one room in a hundred
([P-5-283](../pillars/P-5-look-and-feel/OPEN.md#p-5-283), [P-5-284](../pillars/P-5-look-and-feel/OPEN.md#p-5-284),
[P-5-285](../pillars/P-5-look-and-feel/OPEN.md#p-5-285), [P-5-288](../pillars/P-5-look-and-feel/OPEN.md#p-5-288)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-399-contract-fixes/cards/03-look.md)).

## What changed

Rooms should look the same as before, with a few small fixes by doors. A cut corner next to a
door now leaves the door's wall at a clean 45 degree slant, never a shallow one that reads as a
small step (a lip). The floor beside a door is always at least as wide as the corridor plus one
body, so no room squeezes you right after you walk in. A rough room's wandering walls no longer
shave its floor too small, and no thin spike of floor is left in a corner.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 399.1 room_0 (seed 2002)

Go to **room_0**, a built room shaped like an L, with doors on its north, east and south walls.
Its two south corners are cut. Stand by the south door and look along the wall each way.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_0)

- [ ] **[MUST]** Does each cut corner by the south door slant off the wall at about 45 degrees,
      with no small step or shallow lip beside the door?
- [ ] **[MUST]** Does the room still look like an L, as before?
- [ ] **[MUST]** Can you walk out of every door and back without getting stuck?

## 399.2 room_11 (seed 2002)

Go to **room_11**, a built room with doors on its north and west walls. Look at the two corners
either side of the west door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_11)

- [ ] **[MUST]** Do both corners by the west door slant at about 45 degrees, with no lip?
- [ ] **[SHOULD]** Does the room keep its pointed east end, as before?

## 399.3 room_2 (seed 2002)

Go to **room_2**, a hewn room with doors on its north, south and west walls. Look at the corner
just south of the west door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_2)

- [ ] **[MUST]** Does the cut corner south of the west door slant at about 45 degrees, with no
      shallow slant that reads as a lip?
- [ ] **[SHOULD]** Does the room still read as a hewn room of a few long flat walls?

## 399.4 Every door (seed 2002)

Walk the whole zone, both the giant fortress and the goblin warren. At each door, step into the
room and look left and right.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1)

- [ ] **[MUST]** Is there no lip or small step in the wall beside any door?
- [ ] **[MUST]** Is the floor just inside every door at least as wide as the corridor, so
      nothing squeezes you as you walk in?
- [ ] **[SHOULD]** Do the rooms look as they did before this step?

## Known, not this step

- A pit's or well's hole can still sit close to a wall or in a room's narrow part
  ([P-5-286](../pillars/P-5-look-and-feel/OPEN.md#p-5-286), [P-5-287](../pillars/P-5-look-and-feel/OPEN.md#p-5-287)); those wait for
  stage C's ports ([P-5-274](../pillars/P-5-look-and-feel/OPEN.md#p-5-274)).

<details>
<summary>Reference</summary>

Task 1 (`generators/outline.py`), each family at its root:

- **lip, rough**: `_door_steps` reads the wall as it will stand (long edges split, `_split_path`)
  and both ways, as the contract does; it runs in rounds while a point goes back (two doors on
  one wall), and a flat-ended finger counts as sharp.
- **lip, built**: a grid corner cut reaching into a door's run (`FACET_DOOR_RUN`) is cut at 45
  degrees on its shorter leg (`_door_legs`, shared with the hewn cut); a Cell is square only
  where the module divides both sides alike.
- **lip, hewn**: `FACET_DOOR_RUN` is `DOOR_REACH - LIP_RUN` (18.5 u, was 18 u).
- **narrow**: where the grown Cells leave a door's floor under 4/3 of the door's width
  (`DOOR_CLEAR_SHARE`, the corridor's 3 H and 1 H), the Cells reaching into the door's way
  (`_door_clear`) join whole; where the wander narrows it, its points there go back
  (`_door_ways_back`).
- **fill**: the wander keeps at least `max(fill - WANDER_TAKE, FILL_FLOOR)` of the Box.
- **sliver**: `_blunt_spikes` cuts only a spike's own corner of a non-convex Cell.

Seed 2002's moved rooms: room_0 and room_11 (built: corner cuts by a door at 45 degrees) and
room_2 (hewn: the cut just past 18 u from the west door, now at 45 degrees). Nothing else moves.

Step 396's 2000-draw sweep (`proto.py 2000 1000`), draws breaching each rule:

| Rule | Before (master) | After |
|---|---|---|
| lip | 19 | 0 |
| narrow | 10 | 0 |
| fill | 2 | 0 |
| sliver | 0 | 0 |
| slot_clear | 28 | 28 |
| slot_neck | 11 | 12 |

The slot rules are [step 399](../pillars/P-5-look-and-feel/slices/S-399-contract-fixes/tasks.md)'s
later tasks.

</details>
