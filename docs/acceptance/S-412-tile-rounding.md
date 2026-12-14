# Step 412: Tile rounding and the size mix

[Step 412](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-412-Req-1](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/requirements.md#s-412-req-1)
([P-5-300](../pillars/P-5-look-and-feel/OPEN.md#p-5-300),
[P-5-301](../pillars/P-5-look-and-feel/OPEN.md#p-5-301)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/cards/03-look.md)).

## What changed

A laid floor is set out in whole tiles from wall to wall. Before this step every room was
stretched or shrunk to the nearest whole tile. A tile is big next to a kobold, so a kobold's
small rooms all grew to the same size, and a giant's great hall could shrink while its medium
rooms grew.

Now each room rounds toward its own size: a small room rounds down, a great hall rounds up,
and a room that no whole tile count fits keeps its size. Small races (kobolds, goblins,
gnolls) may end a floor on a half tile at one wall, as the old zones do. Rooms at both ends
of a stair still round to the nearest tile, so the stair still fits.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 412.1 A kobold warren's small rooms are small again (seed 8)

Go to **room_3**, **room_7** and **room_8**, the warren's small rooms. Before this step each
was about as wide as a medium room. Now they are about three quarters of that, clearly
smaller than the medium rooms next to them. The great hall **room_4** is still by far the
biggest room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&layout=graph&verticality=moderate&room_count=12&seed=8&generate=1&focus=room_3)

- [ ] **[MUST]** Are room_3, room_7 and room_8 clearly smaller than the medium rooms (room_1, room_9)?
- [ ] **[MUST]** Is room_4, the great hall, clearly the biggest room in the zone?
- [ ] **[MUST]** Can you walk into each small room and back out through every door?
- [ ] **[SHOULD]** Does a small room still feel big enough for a kobold to use, not a closet?

## 412.2 A giant fortress keeps its hall and its small rooms (seed 50)

Go to **room_5**, the great hall, then to **room_3**, **room_8** and **room_11**, the small
rooms. The great hall is never rounded down now, and the small rooms no longer round up to a
medium room's size. Look at the floor tiles at the walls: in almost every room the tiles
meet both opposite walls as whole tiles.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=giant&layout=graph&verticality=moderate&room_count=12&seed=50&generate=1&focus=room_5)

- [ ] **[MUST]** Is room_5 clearly the biggest room in the zone?
- [ ] **[MUST]** Are room_3, room_8 and room_11 clearly smaller than room_5 and the medium rooms (room_2, room_7)?
- [ ] **[MUST]** In room_5 and the small rooms, does the tile pattern meet each wall on a tile's edge, with no thin sliver of tile at one wall?
- [ ] **[SHOULD]** Do the rooms still look like a giant built them, not cramped?

## Known, not this step

- A giant's great hall is still not as far ahead of its median room as stock's. That needs a
  smaller giant floor tile, not rounding
  ([S-412 archive follow-up 2](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/archive.md#follow-ups)).
- A rough rock floor is rounded too, although its floor isn't laid in tiles
  ([S-412 archive follow-up 4](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/archive.md#follow-ups)).
- Zones with no race (a human dungeon) are never tiled
  ([S-412 archive follow-up 1](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

- The change: `LayoutGenerator._size_built_rooms` in
  [`generators/layout.py`](../../generators/layout.py) rounds a room by its Size_Class
  (`covered.whole_tiles` with a class band, `TILE_TOWARD`, `covered.HALF_TILE_H`); both rooms
  of a stair round to the nearest whole count (`_stair_rooms`). `_resolve_crossings` tries a
  raced link's doors along its walls, then a detour, before it splits the link through a room
  (`_way_round`).
- Look zones (moderate, 12 rooms, home theme): kobold 8, small room_3, room_7, room_8 at
  8.4 H square (11.2 H before), great hall room_4 22.5 x 26.0 H; giant 9, great hall room_3
  23.7 x 26.0 H, small room_7, room_8, room_9 at 10.2 H square, 23 of 24 built axes on a whole
  tile.
- 412.2 re-picked on master 44c60df (2026-12-14): seed 9 now builds room_3 as a small
  storeroom of 5 x 7 tiles, bigger than its medium rooms, and its great hall room_5 at
  7.7 x 7 tiles. Seed 50 instead (giant tile 74.5 u, H 22 u): great hall room_5 (throne, a
  plain box) 23.7 H square, 7 x 7 tiles; small room_3 and room_8 10.2 H square (3 x 3 tiles),
  small room_11 13.5 H square (4 x 4); medium room_2 and room_7 16.9 x 23.7 H (5 x 7); the
  next biggest room after the hall is room_7. Every room's floor is built: 24 of 24 axes on a
  whole tile.
- Built mesh, seeds 1-20: great hall over median room kobold 2.47 -> 3.31, lizardman
  2.35 -> 3.32, giant 2.26 -> 2.51 (bar 2.61, not met). Whole-tile share of raced built axes
  2086/2348 -> 1709/2346 (0.89 -> 0.73; stock 82% by S-311's measure, 0.69 by step 412's).
  The per-race numbers are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/archive.md).

</details>
