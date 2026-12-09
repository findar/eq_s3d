# Step 380: Typed room swap

[Step 380](../pillars/P-5-look-and-feel/slices/S-380-typed-room-swap/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-380-Req-1](../pillars/P-5-look-and-feel/slices/S-380-typed-room-swap/requirements.md#s-380-req-1). It comes from
[step 377](S-377-light-balance.md), which took some lights out of the rooms and put webs, rocks and tables in their
place, but not in a themed dungeon's rooms. Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-380-typed-room-swap/cards/03-look.md)).

## What changed

**Themed rooms get things that fit them.** A themed dungeon (a fortress, a temple, a wizard's lair) names its rooms:
a barracks, a forge, a shrine. Step 377 gave these rooms fewer lights, like every room, but nothing in their place,
so they looked bare. Now each one gets more of its own kind of things:

- a barracks: racks of weapons, sacks or furs, stools;
- a forge: a tool rack or tools, and a heap of ore in a corner;
- a laboratory: a table or shelf, a chair, jars and pots;
- a shrine: rows of benches and a rug, and no webs;
- the inner sanctum: a rug and urns;
- a throne room: trophies or weapons along the wall;
- an armory, a gatehouse, a warren, a flooded gallery and a plain passage: a little more of what they already held.

Rooms that were already as full as a plain room (storerooms, ossuaries, vaults, the entry hall) are the same as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 380.1 The fortress

The fortress of [377.1](S-377-light-balance.md#3771-the-fortress-throne-room). Its throne room, **room_4**, now has a
trophy along a wall next to its banners and braziers. Its barracks, **room_1**, came out the same as before on this
seed (two chests and a torch): the new lines are chances, and none came up here. Test 380.3 has barracks that got them.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_4, does the trophy look like it belongs in a throne room?
- [ ] **[SHOULD]** Do the fortress's rooms look about as full as a plain dungeon's rooms?

## 380.2 The temple

A temple. Its two shrines, **room_2** and **room_3**, now have two benches in a row each, and room_3 a rug. The inner
sanctum, **room_4**, has a rug. No shrine has webs.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=temple&decor=normal&seed=7&generate=1)

- [ ] **[MUST]** In room_2 and room_3, do the benches stand in a row like pews, not in a heap?
- [ ] **[MUST]** Are the shrines free of webs?
- [ ] **[SHOULD]** In room_4, does the rug lie on open floor, clear of the throne and the walls?

## 380.3 A barracks and a forge

Two rooms that show the new things well. The fortress's barracks, **room_1**, has a weapon rack, two sacks, two
chests, a torch and a rock (four things before).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=3&generate=1)

The lava forge's forge, **room_3**, has a tool rack, a tool and a heap of ore, with a barrel, chests, an urn, a torch,
a rock and bones.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&decor=normal&seed=8&generate=1)

- [ ] **[MUST]** Does the barracks look lived in by soldiers: gear and sacks along the walls?
- [ ] **[MUST]** Does the forge look like a smithy: tools and a heap of ore, not just rocks?
- [ ] **[SHOULD]** Do the racks and sacks stand against the walls, leaving the room clear to walk?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The counts come from placing the Props on
  the build's own rooms, not from looking.
- **A forge often has no forge, and a barracks often has no beds.** The forge's forge, anvil and barrel, and the
  barracks' bunks, are placed whole or not at all, and in about a third of these rooms there is no spot for them. That
  was so before this step too.
- **Some themes stay sparse on purpose.** A temple's or tomb's ossuary and entry hall hold fewer things than a plain
  room, because those themes ask for little rubble (a temple) or almost no light (a tomb).

## Reference

<details>
<summary>Measurements</summary>

Every themed dungeon (11 themes; the cave has no lights, so it had no cut), Normal, seeds 1-40. Props are placed on the
build's own room contexts the way the build places them. "Not bare" leaves out the rooms that take only their Dressing:
a room type's rooms are the same rooms in every theme, so they share their bare draws.

| Room type | Kind | Rooms | Props per room | Not bare | Light share |
|---|---|---|---|---|---|
| armory | chamber | 123 | 5.05 → 5.39 | 6.14 → 6.57 | 0.155 → 0.145 |
| barracks | chamber | 90 | 3.43 → 4.79 | 5.05 → 7.08 | 0.227 → 0.162 |
| flooded gallery | chamber | 30 | 4.13 → 4.87 | 5.75 → 6.85 | 0.089 → 0.075 |
| forge | chamber | 57 | 4.04 → 4.58 | 6.08 → 6.92 | 0.148 → 0.138 |
| laboratory | chamber | 30 | 3.83 → 4.77 | 5.84 → 7.32 | 0.191 → 0.154 |
| shrine | chamber | 86 | 4.76 → 5.38 | 5.70 → 6.51 | 0.513 → 0.458 |
| shrine | lair | 19 | 5.89 → 7.32 | 6.79 → 8.71 | 0.393 → 0.317 |
| warren | chamber | 83 | 3.66 → 4.83 | 4.43 → 5.88 | 0.204 → 0.155 |
| gatehouse | entrance | 120 | 3.50 → 3.67 | 4.33 → 4.56 | 0.452 → 0.432 |
| inner sanctum | deep | 160 | 7.06 → 8.14 | 7.82 → 9.18 | 0.614 → 0.533 |
| throne | deep | 120 | 7.47 → 7.66 | 8.45 → 8.68 | 0.327 → 0.319 |
| passage | passage | 35 | 1.34 → 1.54 | 3.13 → 3.60 | 0.404 → 0.352 |

A plain dungeon's rooms of each kind, same seeds (all / not bare): chamber 5.43 / 6.91, entrance 3.54 / 4.53, deep
8.22 / 9.00, passage 1.71 / 3.62, lair 8.70 / 9.32. A plain dungeon has no room types, so it places as before, and
its bands (`tests/test_decor_bands.py`, seeds 0-80, four roll salts) are unchanged.

</details>
