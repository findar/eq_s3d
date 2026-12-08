# Step 328: Floor features build

[Step 328](../pillars/P-7-engaging/slices/S-328-floor-features-build/tasks.md) is part of [P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It builds the
[step 320 design](../pillars/P-7-engaging/slices/S-320-floor-features/design.md).

## What changed

Room floors are no longer all flat. A forge can have thin glowing cracks of lava in its floor,
lava pouring down a wall into its pool, an island in the middle of its pool with a stone bridge
out to it, or a long channel of lava under a bridge that crosses the room high up. A temple's
shrine can hold a shallow basin of water you wade through or a deeper pool, a sanctum can have
a slimy green pool, and a ritual room can have part of its floor sunk down a few steps. A
collapsed gallery or a prison cell can have a deep pit with a ramp down into it.

Every one of these can be walked into and back out of, and none of them blocks the way between
the room's doors.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link. Use
**Map** to find each room by name.

## 328.1 A lava forge: an island, a lavafall and glowing cracks

A lava forge of 12 rooms. The forge **room_7** has an island in its lava pool with a stone bridge
from it toward the room's door. The forge **room_3** has lava pouring down the wall nearest its
pool, across the floor and into the pool. The collapsed galleries **room_9** and **room_11** each
have a thin glowing crack in the floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=5&generate=1)

- [ ] **[MUST]** In room_7, walk across the bridge onto the island and back. Is the bridge flat
      and level with the floor at both ends, with no step up or gap?
- [ ] **[MUST]** Does the island stand in the lava with lava all round it, apart from the bridge?
- [ ] **[SHOULD]** Does the island look like rock standing up out of the lava, not a box?
- [ ] **[MUST]** In room_3, does the lava come down the wall from near the ceiling, run across the
      floor and pour over the pool's edge into the lava below?
- [ ] **[MUST]** Does the lavafall sit on the wall (not floating off it, not hidden inside it), on
      a wall with no doorway in it?
- [ ] **[MUST]** In room_9 and room_11, is each crack a thin line of glowing lava a step down
      in the floor? Can you step into it and straight back out?
- [ ] **[SHOULD]** Do the cracks look like cracks in the rock, not long pools?

## 328.2 A temple: a basin, a sunk pool and a sunken floor

A temple of 12 rooms. The shrine **room_4** has a shallow basin of water level with the floor
that you wade through. The inner sanctum **room_7** has a pool sunk a little under the floor. The
ritual chamber **room_10** has part of its floor sunk about a man's height, with steps down on
the side toward its doors.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&layout=graph&verticality=moderate&room_count=12&seed=7&generate=1)

- [ ] **[MUST]** In room_4, is the basin's water just under the floor's edge, and can you walk
      into it and out the other side?
- [ ] **[MUST]** In room_7, is the pool's water a little under the floor, with a clear edge round
      it? Can you climb out of it?
- [ ] **[MUST]** In room_10, walk down the steps into the sunken floor and back up. Are the
      steps an easy height, with no gap at the top or the bottom?
- [ ] **[MUST]** Does the sunken floor have walls down its sides with no hole you can see
      through?
- [ ] **[SHOULD]** Does the sunken floor look like part of the room someone built, not a hole?

## 328.3 Slime pools

A corrupted sanctum of 12 rooms. The ossuaries **room_2** and **room_4** each hold a pool of
green slime. The shrine **room_1** and the inner sanctum **room_6** each hold a shallow basin.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=corrupted_sanctum&layout=graph&verticality=moderate&room_count=12&seed=6&generate=1)

- [ ] **[MUST]** In room_2 and room_4, is the pool green slime, not water? Can you get in and out?
- [ ] **[SHOULD]** Does the slime look thick and dirty, not like clear water tinted green?

## 328.4 A lava channel under a bridge

A lava forge of 12 rooms. A corridor crosses high over the forge **room_2** on a bridge. The
forge's lava lies as a long channel under the bridge, running the same way, with thin glowing
cracks beside it. (Seed 2's channel lay hidden under its bridge; [step 339](S-339-cracks-and-basins.md)
widened it, and it no longer fits there, so this test moved to seed 28.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=28&generate=1)

- [ ] **[MUST]** Stand on the bridge in room_2 and look down. Is the lava channel right under you,
      running along the bridge?
- [ ] **[MUST]** On room_2's floor, can you walk from each of its doors to every other one without
      crossing the lava?
- [ ] **[SHOULD]** Does it look like a river of lava the bridge was built to cross?

## 328.5 A pit with a ramp

A tomb of 12 rooms. The collapsed gallery **room_9** has a deep pit, about two man-heights, with
a ramp down one long side from the end nearest the doors.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=tomb&layout=graph&verticality=moderate&room_count=12&seed=6&generate=1)

- [ ] **[MUST]** Walk down the ramp to the bottom of the pit and back up. Can you do it without
      jumping or falling?
- [ ] **[MUST]** Are the pit's sides closed, with no hole you can see through to the outside?
- [ ] **[SHOULD]** Does it look like a pit dug into the floor, with a ramp someone cut?

## Known, not this step

- A pool's steam is not built yet; it is a follow-up in the step's
  [archive](../pillars/P-7-engaging/slices/S-328-floor-features-build/archive.md#follow-ups).
- Many sunken floors and pits that a room asks for don't fit beside its pillars and other
  solids, so they are rarer than the design's rates: see the step's
  [follow-ups](../pillars/P-7-engaging/slices/S-328-floor-features-build/archive.md#follow-ups).
- An island carries no treasure yet, and the **Map** doesn't draw islands or bridges: see the
  step's [follow-ups](../pillars/P-7-engaging/slices/S-328-floor-features-build/archive.md#follow-ups).

<details>
<summary>Reference</summary>

Each zone was built through the server's `/api/generate` (controls mode, the controls in its
link) on the branch, each on its first attempt with no warnings; the same controls and seed
through `plan_to_spec` give the same rooms. Human height H = 6 u.

| Test | Zone | Room | What | Size |
|---|---|---|---|---|
| 328.1 | lava_forge, seed 5 | room_7 (forge) | island in `lava_7`, footbridge 2 H wide | island 2 to 3.5 H across, top at the floor |
| 328.1 | lava_forge, seed 5 | room_3 (forge) | lavafall into `lava_3` | 2 to 4 H wide, wall top to the sheet (17.1 u down) |
| 328.1 | lava_forge, seed 5 | room_9, room_11 (collapsed galleries) | fissures `fissure_9`, `fissure_11` | 1.5 to 2 u wide; sheet 1 u, bed 2 u down |
| 328.2 | temple, seed 7 | room_4 (shrine) | basin `basin_4` | sheet 0.9 u down, bed at most 2.5 u |
| 328.2 | temple, seed 7 | room_7 (inner sanctum) | sunk pool `pool_7` | sheet 2 u down |
| 328.2 | temple, seed 7 | room_10 (ritual chamber) | sunken floor | 6.67 u down |
| 328.3 | corrupted_sanctum, seed 6 | room_2, room_4 (ossuaries) | slime `slime_2`, `slime_4` | sheet 2 u down |
| 328.3 | corrupted_sanctum, seed 6 | room_1 (shrine), room_6 (inner sanctum) | basins `basin_1`, `basin_6` | sheet 0.9 u down |
| 328.4 | lava_forge, seed 28 (step 339) | room_2 (forge, bridged) | channel `lava_2`, fissures `fissure_2`, `fissure_14` | 6.6 u and 3.8 u past the deck's sides |
| 328.5 | tomb, seed 6 | room_9 (collapsed gallery) | pit with a ramp | 13.18 u deep, ramp pieces at most 2.5 u rise |

None of these was looked at in the 3D viewer by the agent that built them.

</details>
