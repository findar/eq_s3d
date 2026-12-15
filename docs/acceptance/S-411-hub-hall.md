# Step 411: Great hall as a hub

[Step 411](../pillars/P-5-look-and-feel/slices/S-411-hub-hall/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-411-Req-1](../pillars/P-5-look-and-feel/slices/S-411-hub-hall/requirements.md#s-411-req-1)
([P-5-318](../pillars/P-5-look-and-feel/OPEN.md#p-5-318)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-411-hub-hall/cards/03-look.md)).

## What changed

A zone built for a race (a lizardman temple, an ogre den) has one great hall: its biggest room.
Most of the time the great hall was the zone's deep end, at the far end of the way, with one
door. So the great hall sat out at the edge of the map, and everything else lay to one side of
it.

Now the great hall gets more ways out. A deep end in a temple or a fortress gets two more doors:
one to a side room, one to more rooms that grow off it. A den in a warren gets a third door. A
big cave on the way gets a door off to the side. So the great hall has rooms round it, and it
sits nearer the middle of the zone.

Zones with no race are not changed at all.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 411.1 A lizardman temple's great hall (seed 15)

Go to **room_6**, the great hall (the temple's deep end). A deep end like this used to have one
door and sit at the far edge of the zone. Now it has three doors, to **room_5**, **room_7** and
**room_8**, and it sits near the middle of the map.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=lizardman&layout=graph&verticality=moderate&room_count=12&seed=15&generate=1&focus=room_6)

- [ ] **[MUST]** On the Map, is room_6 the biggest room?
- [ ] **[MUST]** Does room_6 have three doors, each to a different room (room_5, room_7, room_8)?
- [ ] **[MUST]** On the Map, does room_6 sit near the middle, with rooms on more than one side of it?
- [ ] **[MUST]** Can you walk from the entrance to room_6, and out through each of its doors?
- [ ] **[SHOULD]** Does it feel like a place the rest of the temple is built round, not a dead end?

## 411.2 An ogre den's great hall (seed 4)

Go to **room_4**, the great hall (the den). Before this step it had two doors and sat out near
the edge of the zone. Now it has three doors, to **room_1**, **room_2** and **room_6**, and it
sits in the middle of the map.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&seed=4&generate=1&focus=room_4)

- [ ] **[MUST]** On the Map, is room_4 the biggest room?
- [ ] **[MUST]** Does room_4 have three doors, each to a different room (room_1, room_2, room_6)?
- [ ] **[MUST]** On the Map, does room_4 sit near the middle, with rooms on more than one side of it?
- [ ] **[MUST]** Can you walk from the entrance to room_4, and out through each of its doors?
- [ ] **[SHOULD]** Do the burrows round it look like they belong to it?

## Known, not this step

- Rooms next to a great hall in the middle sometimes lose a planned link, where two of their
  passages would cross. The zone is still walkable; the link is just not built.
- In about one zone in ten the hall still has one or two doors (the rule had no room left to
  grow), or another huge room is drawn bigger than the hub.

<details>
<summary>Reference</summary>

- The rules: `deep_hub`, `deep_hub_large`, `cave_hub` and the widened `great_hall` in
  [`rules/topology/classic_eq.toml`](../../rules/topology/classic_eq.toml); `deep_hub` and
  `cave_hub` in [`rules/topology/warren.toml`](../../rules/topology/warren.toml). Each is
  offered only to the races with a size mix (`when = { race = [...] }`). The engine learned a
  `size` on a match node and `once = true` ([`docs/TOPOLOGY_RULES.md`](../TOPOLOGY_RULES.md)).
- The look zones as the probe builds them (moderate, 12 rooms, each race's home theme):
  lizardman seed 6, room_4, 3 links, 0.10 of the half diagonal from the centre (before: the
  deep end room_9, 1 link, 0.74); ogre seed 8, room_4, 3 links, 0.09 (before: room_4, 2 links,
  0.49). Both re-picked after the merge of master 60d39736 and the walk fixes (`e7c20163`):
  the same rooms, both walk and quality checks pass.
- 411.1 re-picked on master 44c60df (2026-12-14): seed 6 now builds room_4 as a small
  sacrifice chamber, and its great hall room_6 (inner sanctum, 3 links) sits 0.36 of the half
  diagonal from the centre. Seed 15 instead: great hall room_6 (inner sanctum, 156 x 155 u,
  21431 u² against 10364 for the next room), links to room_5 (west), room_7 (north) and
  room_8 (east), 0.04 of the half diagonal of the rooms' bounding box from its centre; the
  build validates.
- 411.2 re-picked on master c26b8aec (2026-12-14). The measure is the probe's: the distance from
  the centre of the bounding box of every room's box (`center_x`, `center_y`, `width`,
  `depth` on the spec) to the great hall's box centre, over that box's half diagonal. On
  41cfbe14 it gives seed 8's room_4 0.09, as above; on master the same room (3 links) sits
  0.34 out, as later steps moved the layout (the zone's room outlines give 0.34 too). Seed 4
  instead: great hall room_4 (throne, deep, huge; 46705 u² against 27455 for the next room)
  links to room_1 (south), room_2 (west) and room_6 (north), 0.04 of the half diagonal from
  the centre (0.04 on the built outlines too), with rooms to its north, west and south; before
  step 411 (7bcd7c11's parent) it had 2 links and sat 0.61 out. The build validates in one
  attempt. Seed 2 is a second choice: room_4, 3 links, 0.07.
- The numbers over seeds 1-20, per race, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-411-hub-hall/archive.md).

</details>
