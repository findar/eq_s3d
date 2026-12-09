# Step 371: Basin symmetry

[Step 371](../pillars/P-7-engaging/slices/S-371-basin-symmetry/tasks.md) is part of [P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It
answers your look at [step 339](S-339-cracks-and-basins.md) (339.3).

## What changed

A basin in a well-built room now sits square in the room. It sits in the middle of the room, or
on a line through the middle, so it is just as far from two walls that face each other. In a
shrine, the dais stands against a wall, and the basin sits on the same line through the middle
as the dais, so the two line up.

A rough pool that someone dug by hand still sits where it lands, lumpy and uneven, as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link. Use
**Map** to find each room by name.

## 371.1 A basin lined up with the dais

A temple of 12 rooms. The shrine **room_4** is a well-built room with one door, a basin of water
and a dais at the far end.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&layout=graph&verticality=moderate&room_count=12&seed=7&generate=1)

- [ ] **[MUST]** Is the basin just as far from the left wall as from the right wall?
- [ ] **[MUST]** Does the basin line up with the dais, both on the same line down the middle of
      the room?
- [ ] **[MUST]** Can you walk from the door past the basin and up onto the dais?
- [ ] **[MUST]** Can you step into the basin and back out?
- [ ] **[SHOULD]** Does it look like the room was built around the basin and the dais?

## 371.2 The dug pool stays as it was

The mine and temple zone. The shrine **room_6** is a rough room with a sunk pool.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_plan=mine_delve,temple&seed=2034&generate=1)

- [ ] **[MUST]** Is room_6's pool still lumpy and uneven, in the same place as at step 339?
- [ ] **[MUST]** Can you get into the pool and back out?

## Known, not this step

- A basin that fits nowhere on the room's middle lines is left out of the room, as a Feature
  that doesn't fit is. None was left out over 50 test zones.
- In an inner sanctum the basin can sit inside the ring of pillars, so one or two pillars may
  be missing from the ring.

<details>
<summary>Reference</summary>

Built through `plan_to_spec` on the branch (graph, moderate, 12 rooms). Human height H = 6 u.

| Test | Zone | Room | What |
|---|---|---|---|
| 371.1 | temple, seed 7 | room_4 (shrine, built, 56 x 84 u, one door on N) | `basin_4`, a rectangle 24.4 x 18.8 u: before 7.1 u and 25.1 u off the room's two axes; after on its N-S axis (0.0 u), 6.0 u toward the door; the dais (19.9 x 20.8 u) against the S wall on the same axis |
| 371.2 | mine_delve,temple, seed 2034 | room_6 (shrine, rough) | `pool_6`, a dug pit, unchanged |

Over temple seeds 1-40 and mine_delve,temple 2031-2040, the 66 built basins sat 0.8 to 54.8 u
(median 4.8 u) off the nearer room axis before this step and 0.0 u after; 6 sit on the room's
exact middle, none was dropped. The 17 dug and hewn pools are unchanged. Rooms holding a built
basin now keep their dais more often (12 to 26) and their altar plinth more often (17 to 36);
8 inner sanctums stand one or two fewer ring pillars.

None of these was looked at in the 3D viewer by the agent that built them.

</details>
