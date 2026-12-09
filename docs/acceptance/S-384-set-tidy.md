# Step 384: Set tidy

[Step 384](../pillars/P-5-look-and-feel/slices/S-384-set-tidy/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-384-Req-1](../pillars/P-5-look-and-feel/slices/S-384-set-tidy/requirements.md#s-384-req-1),
[S-384-Req-2](../pillars/P-5-look-and-feel/slices/S-384-set-tidy/requirements.md#s-384-req-2) and
[S-384-Req-3](../pillars/P-5-look-and-feel/slices/S-384-set-tidy/requirements.md#s-384-req-3). It tidies four small
things left by [step 365](S-365-seat-spots.md) and [step 381](S-381-typed-room-sets.md).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-384-set-tidy/cards/03-look.md)).

## What changed

**A forge that was missing now stands.** In one mine, every spot at the back of a forge room would have blocked the
way between its doors, so the room got no forge at all. Now, when the back of the room is no good, the forge tries
the rest of the room.

**No second forge.** A lava forge sometimes asked for two forge sets. A room only ever holds one forge, so the second
was thrown away. Now it asks for one.

**A moved seat stays out from under a light.** When the build finds a thing that cuts the floor, it moves it to
another spot. That move could put a stool right under a torch. Now a moved stool, chair or bench keeps clear of
lights, and a moved light keeps clear of seats, the same way placing them does. You can't move things by hand: this
move only happens inside the build, so there is nothing new to click.

**The rule page counts the room's set.** The decor rule page (`draw-decor`) now counts a forge's forge, a barracks'
beds, a laboratory's desk and a storeroom's crates in its "Props a room" numbers. This changes no zone.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 384.1 The mine forge

A mine delve. Its forge, **room_3**, is a small room left empty on purpose, so it holds only a chest and two urns by its
treasure spot, and now a forge with an anvil and a barrel beside it, near the chest. Before, it had no forge.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=mine_delve&decor=normal&seed=39&generate=1)

- [ ] **[MUST]** In room_3, is there a forge with an anvil right next to it?
- [ ] **[MUST]** Can you still walk between the room's doors, and reach the chest?
- [ ] **[SHOULD]** Does the forge look like it belongs there, not jammed in?

## 384.2 The fortress guard stools

The fortress of [365.1](S-365-seat-spots.md#3651-the-guards-stool). Its gatehouse, **room_0**, has a stool by each of
its two stone blocks, and a guard's torch on the wall. This step's change is to the build's own move, which runs only when a
thing cuts the floor, so the room should look as it did in 365.1.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_0, is each stool out from under the torch?
- [ ] **[SHOULD]** Does room_0 look the same as when you checked 365.1?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The counts come from placing the Props on
  the build's own rooms, not from looking.
- **The rule page's counts now read high for typed rooms.** It counts every bed a barracks asks for, but a row often
  fits fewer beds than it asks for, so a barracks really holds fewer.

## Reference

<details>
<summary>Measurements</summary>

Themed dungeons (fortress, ice keep, lava forge, mine delve, war city, wizard lair, temple, tomb, warren), Normal,
seeds 1-40, Props placed on the build's own room contexts the way the build places them.

| What | Before | After |
|---|---|---|
| Moves (the build's move, tried for every seat and light) | 8601 | 8410 |
| Moves that put a seat by a light, or a light by a seat | 553 | 0 |
| Second forge sets thrown away | 6 (in 6 lava forges) | 0 |
| Forge rooms with no forge | 1 (mine delve 39 room_3) | 0 |

Typed rooms' Props per room, the rule's expected count against what's placed (before → after expected; placed is
the same but for mine delve's forge, 6.81 → 6.93):

| Theme | Room type | Rooms | Expected before | Expected after | Placed |
|---|---|---|---|---|---|
| fortress | barracks | 30 | 6.85 | 10.24 | 7.93 |
| ice keep | barracks | 30 | 5.23 | 8.05 | 5.97 |
| war city | barracks | 30 | 7.40 | 11.30 | 8.67 |
| lava forge | forge | 30 | 5.63 | 7.16 | 6.07 |
| mine delve | forge | 27 | 8.31 | 10.14 | 6.93 |
| wizard lair | laboratory | 30 | 5.79 | 8.05 | 7.03 |

The rule page's "Props a room" by recipe (before → after): forge 7.9 → 8.5, barracks 10.0 → 11.2, laboratory
8.5 → 9.3, storeroom 8.5 → 9.7. The dungeon's bands (`tests/test_decor_bands.py`, seeds 0-80, four roll salts): see
the step's archive.

</details>
