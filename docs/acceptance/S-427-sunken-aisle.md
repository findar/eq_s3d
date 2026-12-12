# Step 427: Sunken aisle and bare dais rooms

[Step 427](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-427-Req-1](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-1) and
[S-427-Req-2](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-2)
([P-5-340](../pillars/P-5-look-and-feel/OPEN.md#p-5-340),
[P-5-352](../pillars/P-5-look-and-feel/OPEN.md#p-5-352)). Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/04-look.md)).

## What changed

You asked for rooms where the middle walkway sits lower than the edges. Now a throne room, a
ritual chamber or a barracks may have a sunken aisle: the walkway from door to door stays on
the floor, and the floor on both sides of it is raised, wall to wall, with steps down into the
walkway all along each side. A door in a side wall keeps its own way down to the walkway, so
that side is cut in two there, like a cross passage in a church.

Also, a room drawn big for a dais now gets its dais. Before, more than a third of them ended
up big and empty.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 427.1 A sarnak throne room with a sunken aisle (seed 1)

Go to **room_5**, the throne room. Come in by the east or west door. The walkway runs straight
across the room between those two doors. The floor along the north and the south walls is
raised, with steps down to the walkway. The north door's way cuts the north side in two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_5)

- [ ] **[MUST]** Does the middle walkway read as a sunken road through the room, lower than its sides?
- [ ] **[MUST]** Do both raised sides meet the walls cleanly, with no gap and nothing poking through?
- [ ] **[MUST]** Can you walk up the steps onto each raised side, and back down?
- [ ] **[SHOULD]** Does the cut in the north side, where the north door comes in, look like it belongs?
- [ ] **[SHOULD]** The two north pieces stand at different heights (the floor rises under one). Does that look all right?

## 427.2 A sarnak barracks with sleeping floors on both sides (seed 6)

Go to **room_6**, a barracks. Its middle walkway runs east to west; the floor along both sides
is raised like long sleeping platforms.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=6&generate=1&focus=room_6)

- [ ] **[MUST]** Does the room read like a long hall with raised floor along both sides?
- [ ] **[SHOULD]** Does it still read as a barracks, even with no rows of pillars?

## 427.3 An ogre throne room's aisle leads to the throne (seed 8)

Go to **room_4**, the throne room in the ogres' warren. Its walkway runs between the east and
west doors, with raised floor on the north and south sides and the throne standing on the
walkway's floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&seed=8&generate=1&focus=room_4)

- [ ] **[MUST]** Does the walkway read as the way through the room, with the sides raised above it?
- [ ] **[SHOULD]** Does the throne on the walkway look like a fair place for it?

## 427.4 Big rooms get their dais (goblin seed 3)

Walk the zone and look at the big, tall rooms. Each one that was made big for a dais should
have one now (a dais, a stage across one end, or a sunken aisle).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** Do the big, tall rooms each have a raised floor of some kind?
- [ ] **[SHOULD]** Do the rooms with a dais still read as the zone's important rooms, not too many of them?

## Known, not this step

- A throne room's rows of pillars, or a barracks', drop out when it takes a sunken aisle: they
  would stand on the raised sides. Pillars along the walkway's edges, like a church's, would be
  a next step.
- The warren races' throne rooms rarely take an aisle (4 to 15 in 160 zones each): their end
  doors often sit near a corner, which leaves one side no floor.
- In a temple or a tomb most rooms are drawn dais rooms, and now each of them gets its dais, so
  there the daises are many.

<details>
<summary>Reference</summary>

- The change: `room_layouts._aisle` (a dais line's `aisle` odds in
  [`rules/rooms/layouts.toml`](../../rules/rooms/layouts.toml): throne and the deep end 0.4,
  ritual chamber 0.3, barracks 1 on its new 0.3 dais line), its sides `room_layouts._raised`
  (the stage's checks). A drawn dais room is typed by `semantics._dais_typed` and takes its
  line in `room_layouts.place` with no second roll, then a stage, an aisle and a smaller dais
  (`DAIS_LAST`) before none.
- Look zones (moderate, 12 rooms): sarnak 1 room_5, a throne room 234 x 228.5 x 90 u, doors E,
  N, W: the south side 226.6 x 61.4 u, 11.37 u high, the north side two pieces 92.5 x 61 u,
  7.66 and 11.37 u high; sarnak 6 room_6, a barracks 152.3 x 152.3 x 75.2 u, doors E, N, W, the
  sides 7.65 u high; ogre 8 room_4, a throne room 234 x 228.5 x 90 u, doors E, S, W, sides
  14.93 u high, the throne a 9 u plinth on the walkway.
- Over seeds 1-160 (nine races at home theme), drawn dais rooms with no dais 1629 of 4270
  (38.1%) before, 195 of 4510 (4.3%) after; 177 aisles. The numbers are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/archive.md).

</details>
