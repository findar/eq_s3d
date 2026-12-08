# Step 333: Cut fit

[Step 333](../pillars/P-7-engaging/slices/S-333-cut-fit/tasks.md) is part of [P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It fixes two
follow-ups of [step 328](S-328-floor-features-build.md): sunken floors and pits that rooms asked for but didn't
get, and an ice keep's guard post that never got its pit.

## What changed

A room that asks for a sunken floor or a pit now gets it far more often. Before, the room put
its pillars, plinths and boulders down first, and the sunken floor or pit came last, so it
seldom found a clear spot. Now the room's main piece goes first (an altar on a dais, an altar
plinth), then the sunken floor or pit, and then the pillars and the rest, which keep off it.
If the sunken floor's or pit's own spot is in the way between the doors, it moves to the
nearest clear floor that fits it.

A room with a sunken floor may have fewer pillars than before, since a pillar no longer stands
where the sunken floor is.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link. Use
**Map** to find each room by name.

## 333.1 A temple: a sunken floor among the pillars

A temple of 12 rooms. The inner sanctum **room_7** has an altar in the middle, seven pillars
standing round the room, and part of its floor sunk about a man's height at its west side, with
steps down on the side toward the doors. Before this step the room had its pillars and no
sunken floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&layout=graph&verticality=moderate&room_count=12&seed=14&generate=1)

- [ ] **[MUST]** In room_7, is there a sunken floor with steps down into it? Walk down the
      steps and back up. Are the steps an easy height, with no gap at the top or the bottom?
- [ ] **[MUST]** Does every pillar stand on the room's floor, none in the sunken floor and none
      cut in half by its edge?
- [ ] **[MUST]** Can you walk from each of room_7's doors to every other one, and round the
      altar, without going down into the sunken floor?
- [ ] **[SHOULD]** Does the room look planned, the sunken floor and the pillars belonging
      together, not one squeezed in beside the other?

## 333.2 A prison cell's pit

A fortress of 12 rooms. The prison cell **room_10** has a deep pit, about two man-heights, with
a ramp down one long side from the end nearest the door: an oubliette. Before this step the room
had no pit.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&layout=graph&verticality=moderate&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Walk down the ramp to the bottom of the pit and back up. Can you do it without
      jumping or falling?
- [ ] **[MUST]** Are the pit's sides closed, with no hole you can see through to the outside?
- [ ] **[MUST]** Can you walk in from the door and round the pit without falling in?
- [ ] **[SHOULD]** Does it look like a pit dug into a cell's floor, not a hole in a corridor?

## 333.3 An ice keep's guard post pit

An ice keep of 12 rooms. The guard post **room_4** has a pit at its far end, away from its door.
Over seeds 1 to 40 no guard post had one before this step.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=ice_keep&layout=graph&verticality=moderate&room_count=12&seed=4&generate=1)

- [ ] **[MUST]** In room_4, walk down the pit's ramp and back up. Can you do it without jumping
      or falling?
- [ ] **[MUST]** Is the way from the door into the room clear of the pit?

## Known, not this step

- About a third of sunken floors and two fifths of pits asked for still don't fit: the room is
  small, has many doors, or its floor isn't flat there. A guard post is a small room with many
  doors, so its pit still fits only 2 times in 5 (seeds 1 to 40).

<details>
<summary>Reference</summary>

Each zone's rooms were read through `plan_to_spec` with the controls and seed in its link on the
branch; the zones were not built through the server's `/api/generate` by the agent. Human
height H = 6 u.

| Test | Zone | Room | What | Size |
|---|---|---|---|---|
| 333.1 | temple, seed 14 | room_7 (inner sanctum, 112 x 84 u) | sunken floor, steps W; altar plinth; 7 pillars | 7.07 u down |
| 333.2 | fortress, seed 13 | room_10 (prison cell, 56 x 84 u) | pit with a ramp, `steps_side` SE | 14.54 u deep |
| 333.3 | ice_keep, seed 4 | room_4 (guard post) | pit with a ramp, `steps_side` SE | 12.31 u deep |

Asked for and placed, 12 themes, graph moderate 12 rooms, seeds 1 to 40: sunken floors 48 of
246 before, 175 of 275 after; pits 27 of 103 before, 61 of 101 after; guard post pits 0 of 4
before, 2 of 5 after.

None of these was looked at in the 3D viewer by the agent that built them.

</details>
