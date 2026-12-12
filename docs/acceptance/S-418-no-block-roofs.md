# Step 418: No block roofs

[Step 418](../pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-418-Req-1](../pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/requirements.md#s-418-req-1)
([P-5-341](../pillars/P-5-look-and-feel/OPEN.md#p-5-341), [P-5-337](../pillars/P-5-look-and-feel/OPEN.md#p-5-337)).
It takes back [step 409](S-409-varied-roofs.md). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/cards/03-look.md)).

## What changed

In [step 409](S-409-varied-roofs.md) the roofs of gnolls, frogloks and sarnaks were cut into flat
blocks, and some blocks hung low with straight upright sides. You said they looked like broken
graphics, and they were also the "thin walls" you saw in froglok rooms in
[step 413](S-413-hub-corridors.md) (413.2). The blocks are gone.

Rooms with rock walls get back the smooth, uneven roof of [step 406](S-406-door-width-ceiling.md):
it rises and falls in slopes, like a cave. Plain square rooms get one flat roof again. Goblins,
kobolds, lizardmen, trolls, ogres, giants and dungeons with no race are not changed at all.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test. Look up as you walk: the roof is what this step is about.

## 418.1 The froglok great hall's roof (seed 33, room_7)

Go to **room_7**, the great hall at the zone's deep end. You saw dirt "walls" hanging in it
before. Its roof should now be smooth rock that dips in places, with no thin walls or blocks
hanging down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=33&generate=1&focus=room_7)

- [ ] **[MUST]** Is room_7's roof free of thin walls, fins or blocks hanging down from it?
- [ ] **[MUST]** Can you walk all over room_7 without bumping into anything hanging from the roof?
- [ ] **[SHOULD]** Does the roof look like a cave roof, uneven but smooth?

## 418.2 Every room of a froglok ruin (seed 40)

This is the zone where you saw "thin walls" in every room (413.2). Start at the great hall
**room_5**, then walk through every room. The rock rooms should have smooth, uneven roofs; the
square rooms (room_9, room_10 and room_11) a flat roof.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=40&generate=1&focus=room_5)

- [ ] **[MUST]** In room_5, is the roof free of thin walls, fins or blocks hanging down?
- [ ] **[MUST]** In every other room, is the roof free of thin walls or blocks hanging down?
- [ ] **[MUST]** Do room_9, room_10 and room_11 have one flat roof each?
- [ ] **[SHOULD]** Do the rock rooms' roofs look like Guk's, rough rock that rises and falls?

## 418.3 A sarnak fortress's roof (seed 1, room_2)

Go to **room_2**, a tall guard post. In [step 409](S-409-varied-roofs.md) (409.2) its roof was
blocks. It should now slope smoothly down in places, with no upright block edges.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** Is room_2's roof free of blocks and straight upright edges?
- [ ] **[MUST]** Are the doorways and the tops of the doors in room_2 whole, with no roof hanging into them?
- [ ] **[SHOULD]** Does the square room next door, room_1, have one flat roof?

## Known, not this step

- Frogloks' and sarnaks' roofs vary less than stock's (their ceiling spread is under stock's
  again, as it was after [step 406](S-406-door-width-ceiling.md)); the numbers are in the
  slice's [archive](../pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/archive.md).
- Where step 406's slope comes down to a wall, the roof can meet the wall low, a narrow strip a
  few units wide. That is the slope, not a block; tell the lead if it reads as a thin wall.

<details>
<summary>Reference</summary>

- The change: step 409's `box_roof`, `outline_roof`, `_add_box_roof` and `_add_panel_steps`
  removed from [`generators/geometry.py`](../../generators/geometry.py), and
  `wall_styles._draw_rooms` in [`generators/wall_styles.py`](../../generators/wall_styles.py)
  draws a varied race's Outline fall again (step 406), as before step 409's commit `94926a27`.
- Look zones (moderate, 12 rooms, home theme): froglok 33 and 40 `sunken_ruin`, sarnak 1
  `fortress`. The hanging-part counts before and after are in the task 1 commit
  (`Task: S-418-no-block-roofs/1`).

</details>
