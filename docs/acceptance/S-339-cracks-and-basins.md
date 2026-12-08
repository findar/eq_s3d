# Step 339: Cracks and basins

[Step 339](../pillars/P-7-engaging/slices/S-339-cracks-and-basins/tasks.md) is part of [P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It
answers your look at [step 328](S-328-floor-features-build.md).

## What changed

A glowing crack of lava in the floor is no longer a straight line. It runs in short pieces that
bend one way and then the other, it gets thin at both ends, and now and then it splits in two.
Only a forge that giants built gets a straight cut, like a channel they made on purpose.

A basin or a pool now looks like the room it is in. In a well-built room it is neat: a
rectangle or a circle. In a rough room it is a lumpy pit someone dug by hand. In a room in
between it looks the way it did before.

The lava channel under a bridge is now wider than the bridge, so you can see it on both sides
when you stand on the bridge. The old test link (seed 2) could not fit a wide channel there, so
step 328's test now uses seed 28.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link. Use
**Map** to find each room by name.

## 339.1 Cracks that look like cracks

A lava forge of 12 rooms. The collapsed galleries **room_9** and **room_11** each have a glowing
crack in the floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=5&generate=1)

- [ ] **[MUST]** Does each crack bend as it goes, not run in one straight line?
- [ ] **[MUST]** Is each crack thinner at its two ends than in its middle?
- [ ] **[MUST]** Can you step into a crack and straight back out, anywhere along it?
- [ ] **[MUST]** Where two pieces of a crack meet, is the lava one piece, with no rock wall
      across it?
- [ ] **[SHOULD]** Does room_9's crack split in two at one bend?
- [ ] **[SHOULD]** Do they look like cracks in the rock?

## 339.2 A giant's straight cut

A lava forge built by giants. The forges **room_4** and **room_8** each have straight lava cuts in
the floor, along the room's walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&dungeon_race=giant&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Is each cut one straight line, the same width all along?
- [ ] **[MUST]** Does each cut run the same way as one of the room's walls?
- [ ] **[SHOULD]** Does it look like a channel the giants cut to work their lava?

## 339.3 A built basin and a dug pit

Two zones. In the temple, the shrine **room_4** is a well-built room with a basin of water. In
the mine and temple zone, the shrine **room_6** is a rough room with a sunk pool.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&layout=graph&verticality=moderate&room_count=12&seed=7&generate=1) (temple, room_4)
- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=sequential&district_plan=mine_delve,temple&seed=2034&generate=1) (mine and temple, room_6)

- [ ] **[MUST]** In the temple's room_4, is the basin a neat rectangle with straight sides?
- [ ] **[MUST]** In room_6, is the pool lumpy and uneven, like a pit dug by hand?
- [ ] **[MUST]** Can you get into each and back out?
- [ ] **[SHOULD]** Does each one fit how well its room is built?

## 339.4 The lava channel under a bridge

A lava forge of 12 rooms. A corridor crosses high over the forge **room_2** on a bridge. The
forge's lava lies as a long channel under the bridge, running the same way, with two cracks
beside it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=28&generate=1)

- [ ] **[MUST]** Stand on the bridge and look down over each side. Can you see the lava below on
      both sides?
- [ ] **[MUST]** Does the channel run the same way as the bridge, under it?
- [ ] **[MUST]** On room_2's floor, can you walk from each of its doors to every other one
      without crossing the lava?
- [ ] **[SHOULD]** Does it look like a river of lava the bridge was built to cross?

## Known, not this step

- Most bridged forges still get a plain pool, not a channel: a channel wide enough to be seen
  past a wide bridge fits in only about a third of them (see the Reference).
- A crack's width stays the same for every race, so a giant's cut is thin in a giant's room.

<details>
<summary>Reference</summary>

Built through `plan_to_spec` on the branch (graph, moderate, 12 rooms). Human height H = 6 u;
a giant's is 22 u.

| Test | Zone | Room | What |
|---|---|---|---|
| 339.1 | lava_forge, seed 5 | room_9, room_11 (collapsed galleries) | `fissure_9` (7 pieces, a fork), `fissure_11` (4 pieces) |
| 339.2 | lava_forge giant, seed 1 | room_4, room_8 (forges) | `fissure_4`, `fissure_16`; `fissure_8`, `fissure_20`, `fissure_32`: one piece each |
| 339.3 | temple, seed 7 | room_4 (shrine, built) | `basin_4`, a rectangle |
| 339.3 | mine_delve,temple, seed 2034 | room_6 (shrine, rough) | `pool_6`, a dug pit |
| 339.4 | lava_forge, seed 28 | room_2 (forge, bridged by `corr_7`) | `lava_2` 6.6 u and 3.8 u past the deck's sides, 370 u² seen from the deck; `fissure_2`, `fissure_14` |

Over seeds 1-40: 95 lava_forge and 56 mine_delve cracks, every one bent (3 to 7 pieces); in
giant lava forges 109 straight cuts in forges and 18 bent cracks in other rooms. Channels seen
on both sides of the deck: lava_forge 3 of 10 bridged forges, mine_delve 3 of 9, giant
lava_forge 3 of 11 (before: lava_forge seed 2's, 17 u across under an 18 u deck, 21 u² seen).

None of these was looked at in the 3D viewer by the agent that built them.

</details>
