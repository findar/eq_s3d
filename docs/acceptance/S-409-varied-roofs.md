# Step 409: Varied roofs

[Step 409](../pillars/P-5-look-and-feel/slices/S-409-varied-roofs/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-409-Req-1](../pillars/P-5-look-and-feel/slices/S-409-varied-roofs/requirements.md#s-409-req-1).
It follows [step 406](S-406-door-width-ceiling.md), which gave gnolls, frogloks and sarnaks
uneven roofs. Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-409-varied-roofs/cards/03-look.md)).

## What changed

In step 406 the roofs of gnolls, frogloks and sarnaks rose and fell in smooth slopes, but only in
rooms with rock walls. Plain square rooms kept one flat roof. Now every room of these races has a
roof made of flat blocks. Some blocks hang lower than the rest, with a straight upright edge
where they meet. Square rooms get them too.

The roof stays at full height in a band along the walls. So the walls, the doorways and the
door tops look as before. No block hangs lower than two bodies over the floor, so you never
bump your head. Next to a raised floor (a dais) or a pillar, the roof stays at full height.

Goblins, kobolds, lizardmen, trolls, ogres and giants keep their roofs as before. So does a
dungeon with no race.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 409.1 A froglok ruin's block roofs (seed 1)

Walk the froglok ruin. **room_1** and **room_7** are square rooms; **room_2** and **room_3**
have rock walls. **room_10** and **room_11** are the low rooms. Look up in each one, then walk
under the low blocks.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&dungeon_theme=sunken_ruin&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_1)

- [ ] **[MUST]** Does the roof in room_1 and room_7 have blocks that hang lower than the rest,
  not one flat roof?
- [ ] **[MUST]** Do room_2 and room_3 have blocks that hang lower too, with flat bottoms and
  upright edges, not smooth slopes?
- [ ] **[MUST]** Can you walk under every block in every room, room_10 and room_11 too, without
  bumping your head?
- [ ] **[MUST]** Is the roof closed everywhere: no gap of sky or a thin black line where blocks
  meet, or where they meet a wall?
- [ ] **[SHOULD]** Do the roofs rise and fall from room to room, so no two rooms look the same?

## 409.2 A sarnak fortress's block roofs (seed 1)

Walk the sarnak fortress. **room_1**, **room_7** and **room_11** are square rooms. **room_2**
and **room_8** are tall rooms where a block hangs far down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&dungeon_theme=fortress&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** Do the square rooms room_1, room_7 and room_11 have blocks that hang lower than
  the rest?
- [ ] **[MUST]** Are the doorways and the tops of the doors the same as before, with the roof at
  full height along the walls?
- [ ] **[MUST]** Can you walk every room and every hall, through every doorway?
- [ ] **[SHOULD]** In room_2 and room_8, does a deep block read as part of the roof, not as a
  pillar that stops short of the floor?

## 409.3 A goblin warren keeps its flat roofs (seed 1)

Walk the goblin warren. Look up in **room_3**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_3)

- [ ] **[MUST]** Are the roofs as before, with no hanging blocks?

## Known, not this step

- Frogloks' roofs read a little less uneven than stock's. A third of their rooms are low (under
  three bodies), and a roof can only drop until two bodies of headroom are left, so a low room
  can't vary much.
- Rooms of these races now read less domed than stock: the roof drops in the middle of a room
  and stays high by the walls.

<details>
<summary>Reference</summary>

- The change: `box_roof`, `outline_roof`, `_roof_draw`, `_panel_fall`, `_cap_falls`,
  `_add_box_roof` and `_add_panel_steps` in
  [`generators/geometry.py`](../../generators/geometry.py) (a ring 1.5 H wide by the walls at
  full height; Box panels 2.5 H; 0.8 of the panels fall, by 0.75 to 1.0 of the most the head room
  lets them, in whole units, and at most the race's `VARIED_FALL`; under 0.4 of the floor; panels within 2 H of a
  Feature, and rooms a Bridge slots, stay flat); `_draw_rooms` in
  [`generators/wall_styles.py`](../../generators/wall_styles.py) draws a varied room no sloped
  fall.
- Seed 1 as built: the froglok ruin's panels fall 0.2 to 3.8 H, leaving 2.1 to 2.7 H of headroom;
  the sarnak fortress's fall 0.4 to 6.4 H, leaving 2.0 to 2.9 H. room_5 in each is a deep room
  that draws no fall.
- Step 394's measure on the built mesh, seeds 1-20, moderate, 12 rooms, each race's home theme,
  ceiling spread before and after (stock): gnoll 0.42 to 0.54 (0.46), froglok 0.35 to 0.35
  (0.51), sarnak 0.28 to 0.42 (0.69). The task commits hold the full tables.

</details>
