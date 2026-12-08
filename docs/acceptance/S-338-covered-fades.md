# Step 338: Covered fades

[Step 338](../pillars/P-5-look-and-feel/slices/S-338-covered-fades/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-338-Req-1](../pillars/P-5-look-and-feel/slices/S-338-covered-fades/requirements.md#s-338-req-1) and
[S-338-Req-2](../pillars/P-5-look-and-feel/slices/S-338-covered-fades/requirements.md#s-338-req-2). It
comes from your looks at [316.1](S-316-covered-halls.md#3161-the-abandoned-temples-halls-and-stairs):
"316: don't notice it, all the texture is the same and it is missing any dirt in temple", and at
[319.1](S-319-ruin-debris-fade.md#3191-dirt-spilling-into-a-ruined-temple): "319: still see a sharp
line where texture breaks". Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-338-covered-fades/cards/04-look.md)).

## What changed

**The abandoned temple.** The dirt was there, but it was the same small picture on every tile, in
every room, hall and stair. From a few steps back it looked like a plain tile pattern. Now the dirt
lies in drifts: thick in some places, thin in others, and clean tiles in between. Each room has its
own drifts, so no two rooms look the same. The drifts carry on through the halls and up the stairs.

**The ruined temple.** Before, the dirt from the mine stopped at the door in a straight line, and
the rubble in the room was a patch with a hard edge. Now the mine's own floor runs in through the
door and slowly fades into the tiles as you walk away. There is no edge to see: not at the door,
and not in the room.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in the test.

## 338.1 The abandoned temple's drifts

The zone of [316.1](S-316-covered-halls.md#3161-the-abandoned-temples-halls-and-stairs). Look at the
temple from above first, then walk it: **room_5**, **room_7**, **room_9**, **room_11**, and the
two stairs, **room_5 to room_8** and **room_8 to room_9**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2031&generate=1)

- [ ] **[MUST]** Can you see dirt on the temple's floor, from above and up close?
- [ ] **[MUST]** Is the dirt in drifts, with clean tiles between, and not the same in every room?
- [ ] **[MUST]** Do the halls and both stairs have drifts too, carrying on from the rooms with no
      line at the door?
- [ ] **[SHOULD]** Does it look like dirt crept in over time, not like a pattern printed on the tiles?
- [ ] **[SHOULD]** Do the tiles still line up under the dirt?

## 338.2 The mine's floor spilling into the ruined temple

The zone of [319.1](S-319-ruin-debris-fade.md#3191-dirt-spilling-into-a-ruined-temple). Go to
**room_3** and stand at the door where the mine's passage (from room_1) comes in.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2005&generate=1)

- [ ] **[MUST]** At the door, does the passage's floor carry on into the room with no line?
- [ ] **[MUST]** Walking away from the door, does the dirt fade into the tiles, with no edge anywhere?
- [ ] **[MUST]** Is the floor clean a few steps past where the dirt ends?
- [ ] **[SHOULD]** Is the edge of the dirt uneven, not a neat half circle round the door?

## Known, not this step

- A dug breach's strip of dirt at a door ([step 281](S-281-covered-floors.md)) and a collapse's
  rubble patch still meet the tiles on the tile grid.
- Where two different passages spill into one room and their doors are close (warren and temple,
  seed 2005, room_3), the two spills still meet with a short line at one door.
- An abandoned room's door to the mine's rock passage keeps its line at the door.
- In the game itself (the client) the fade uses the game's own blend, as the wilderness does; it was
  not looked at in the client.

<details>
<summary>Reference</summary>

Code: `generators/covered.py` `fade_amount` (the drift and spill fields), `fade_name`, `_drift`,
`_ruin_fade`; `generators/geometry.py` `MeshBuilder._fade_faces` (cuts the floor on a 6 u grid and
gives each corner its weight) and `_blend_id`; `to_ter` writes version 3 when a blend is there.

Seed 2031 before this step: no commit dropped the temple's cover. At step 316's `faff271a` and at
master `d2feff77` every laid floor face of the temple (rooms, 4 halls, 2 stairs) wore the one
quarter-cover picture (1489 and 1551 faces, 46 bare dais tops); the GLB you looked at carried it.
It repeated every 28.1 u tile, so it read as a plain pattern.

Seed 2031 after: per room, the floor where the dirt shows more than half: room_5 70%, room_7 87%,
room_8 39%, room_9 59%, room_10 28%, room_11 46%. Over seeds 2001-2040 (mine_delve, temple), 10 of
10 abandoned rooms, 8 of 8 halls and 2 of 2 stairs wear drifts; mean 56% (22% to 87%) per room.

Ruin doors (mine_delve, temple sequential and warren, temple intrusion), seeds 2001-2010, 8 doors:
hard cut in the floor's picture within the spill's reach (u), sampled every 0.5 u: before, 145 on
the door lines and 1284 in the rooms; after, 24.5 and 0 (the 24.5 is the two close spills of warren
seed 2005 room_3).
Seed 2005 room_3 (mine): 18 and 109 before, 0 and 0 after.

</details>
