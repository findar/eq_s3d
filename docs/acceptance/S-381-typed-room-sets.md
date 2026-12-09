# Step 381: Typed room sets

[Step 381](../pillars/P-5-look-and-feel/slices/S-381-typed-room-sets/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-381-Req-1](../pillars/P-5-look-and-feel/slices/S-381-typed-room-sets/requirements.md#s-381-req-1) and
[S-381-Req-2](../pillars/P-5-look-and-feel/slices/S-381-typed-room-sets/requirements.md#s-381-req-2). It comes from
[step 380](S-380-typed-room-swap.md), which found that a forge often had no forge and a barracks often had no beds.
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-381-typed-room-sets/cards/03-look.md)).

## What changed

**A themed room now always has the thing that says what it is.** Some rooms in a themed dungeon have a set of things
that belong together:

- a forge: a forge with an anvil next to it (and sometimes a barrel);
- a barracks: beds in a row;
- a laboratory: a desk with a chair;
- a storeroom: a pile of crates.

Before, the forge set never fit: it looked for a spot right against the far wall, where a forge is too big to stand.
A barracks lost all its beds when one more bed would not fit in the row. A rule that puts fewer tables in plain rooms
also took the beds and desks out of these rooms. And a room left empty on purpose (about a third of them) had none.

Now the set goes in first, right after the things round a boss or a chest. It looks for a spot where the whole set
fits, tries a smaller forge or bed if the big one won't go, and keeps a shorter row of beds rather than none. Even a
room left empty on purpose gets its set, and nothing else.

Plain dungeons have no room types, so they are the same as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 381.1 The lava forge

The lava forge of [380.3](S-380-typed-room-swap.md#3803-a-barracks-and-a-forge). Its forge, **room_3**, now has a
forge with an anvil and a barrel next to it, among its tool rack, tool, heap of ore, chests and urn. Its other forge,
**room_1**, was empty on purpose; now it holds just a forge, an anvil and a barrel.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&decor=normal&seed=8&generate=1)

- [ ] **[MUST]** In room_3 and room_1, does the forge stand with its anvil right next to it?
- [ ] **[MUST]** Does each forge stand on open floor, not poking into a wall?
- [ ] **[SHOULD]** Is the forge toward the back of the room, away from the way in?

## 381.2 The fortress barracks

The fortress of [380.3](S-380-typed-room-swap.md#3803-a-barracks-and-a-forge). Its barracks, **room_1**, now has two
beds in a row along with its chests, rack, sacks, torch and rock. Its other barracks, **room_3**, was empty on purpose
but for a chest; now it has rows of beds (seven) and the chest.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=3&generate=1)

- [ ] **[MUST]** In room_1 and room_3, do the beds stand side by side in rows, like bunks?
- [ ] **[MUST]** Can you still walk from each door through the room?
- [ ] **[SHOULD]** Does room_3 look like a place soldiers sleep, not too crowded?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The counts come from placing the Props on
  the build's own rooms, not from looking.
- **One forge in 27 mine forges still has none** (mine delve seed 39, room_3): every spot at its far end would block
  the way between its doors.
- **A big barracks can hold many beds.** The fewer-tables rule no longer cuts the beds, so a war city's barracks holds
  up to eight.

## Reference

<details>
<summary>Measurements</summary>

Themed dungeons, Normal, seeds 1-40, Props placed on the build's own room contexts the way the build places them.
"Holds its set" counts every room, the ones left empty on purpose too.

| Theme | Room type | Rooms | Holds its set before | After |
|---|---|---|---|---|
| lava forge | forge | 30 | 0 | 30 |
| mine delve | forge | 27 | 0 | 26 |
| fortress | barracks | 30 | 9 | 30 |
| war city | barracks | 30 | 9 | 30 |
| ice keep | barracks | 30 | 6 | 30 |
| wizard lair | laboratory | 30 | 14 | 30 |
| fortress | storeroom | 37 | 26 | 37 |
| lava forge | storeroom | 48 | 36 | 48 |
| mine delve | storeroom | 40 | 29 | 40 |
| warren | storeroom | 53 | 43 | 53 |
| wizard lair | storeroom | 58 | 45 | 58 |

Props per room (all rooms, before → after): fortress barracks 5.07 → 8.33, war city barracks 5.43 → 9.07, ice keep
barracks 3.87 → 6.33, lava forge forge 4.13 → 6.47, mine forge 5.07 → 7.30, laboratory 4.77 → 7.43. A plain dungeon's
chamber holds 5.74. The plain dungeon's bands (`tests/test_decor_bands.py`, seeds 0-80, four roll salts) are
unchanged: see the step's archive.

</details>
