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

Go to **room_0**, a built room shaped like an L, with doors on its north and south walls. Its two
north corners are cut, one each side of the north door, and so is its south-west corner, just west
of the south door (the way in). Stand by each of those doors and look along the wall each way.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_0)

- [ ] **[MUST]** Does each cut corner by the north and south doors slant off the wall at about 45
      degrees, with no small step or shallow lip beside the door?
- [ ] **[MUST]** Does the room still look like an L, as before?
- [ ] **[MUST]** Can you walk out of every door and back without getting stuck?

## 399.2 room_11 (seed 2009)

Go to **room_11**, the goblins' small built throne room, with doors on its north and west walls.
Look at the two corners either side of the north door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_11)

- [ ] **[MUST]** Do both corners by the north door slant at about 45 degrees, with no lip?
- [ ] **[SHOULD]** Does the room keep its east end with both corners cut off?

## 399.3 room_1 (seed 2003)

Go to **room_1**, a hewn room with doors on its north, south and west walls. Look at the corner
just east of the north door.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2003&generate=1&focus=room_1)

- [ ] **[MUST]** Does the cut corner east of the north door slant at about 45 degrees, with no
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

As built now (2026-12-14), seed 2002 no longer has those room_2 and room_11 cuts: room_2 is a built
armory and room_11 a hewn goblin throne room, neither with a 45 degree cut by a door. room_0 is an L
(its south-east corner the L's notch) with doors north (corr_13) and south (the way in): its north
corners are cut at 41 and 49 degrees, each ending 19 u from the north door, and its south-west corner
at 41 degrees, ending 8 u from the south door. 399.2 and 399.3 moved to other seeds of the same plan:

| Test | Room | Doors | Cut by the door |
|---|---|---|---|
| 399.2 | seed 2009 room_11 (built goblin throne, 57 x 48 u) | north corr_10, west corr_11 | NW and NE corners, 45 degrees, 10 u long, each ending 12.5 u from the north door's edge; east corners cut too (NE 45, SE 40 degrees) |
| 399.3 | seed 2003 room_1 (hewn giant storeroom, 572 x 544 u) | north corr_7, south corr_5, west corr_1 (the goblins' hole) | NE corner, 47 degrees, 163 u long, ending 18.3 u from the north door's edge |

Each read from the room's outline (`layout.rooms[id].outline`) and its wall faces in the glb (facing
45 degrees off the walls, 47 at seed 2003), with no short step between the cut and the door's wall.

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
