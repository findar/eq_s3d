# Step 406: Door width and ceiling

[Step 406](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-406-Req-1](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/requirements.md#s-406-req-1)
and [S-406-Req-2](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/requirements.md#s-406-req-2).
It is the third build step of the race build profile
([P-5-274](../pillars/P-5-look-and-feel/OPEN.md#p-5-274); step 394's
[profile values](../pillars/P-5-look-and-feel/slices/S-394-race-homes/design.md#profile-values-step-395)),
after [step 401](S-401-size-mix-doors.md)'s size mix and door places. Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/cards/04-look.md)).

## What changed

In the old race homes the doors are not all one size. Goblins, ogres and trolls dig doorways as
wide as a hall and a half; lizardmen and humans keep them narrow. Ours were all one width, the
width of the hall behind them. Now a race's doorway is its own width where it meets the room,
and the hall behind it stays the usual width: the hall's walls slant out to meet the wider
doorway, like a dug mouth ([step 392](S-392-dug-mouths.md)). This happens on plain halls only:
stairs, framed doors, breaches and the entry keep their doors as before.

Roofs change by race too. Goblins, kobolds and lizardmen keep flat roofs. Gnolls, frogloks and
sarnaks get uneven roofs that rise and fall across the room. Ogres, trolls and giants get domed
roofs in about half their rooms: higher over the middle of the room, lower by the walls.

A dungeon with no race is built as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

## 406.1 An ogre warren's domes and doors (seed 1)

Walk the ogre warren. Its throne room, **room_5**, and **room_2** and **room_8** have domed
roofs: stand in the middle and look up, then walk to a wall. Look at each doorway where a level
hall or a ramp comes in. (room_2's stair tower down to room_6 keeps its old door, as stairs do.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_5)

- [ ] **[MUST]** Is the roof in room_5, room_2 and room_8 higher over the middle than by the
  walls?
- [ ] **[MUST]** Are the doorways of level halls and ramps wider than the halls behind them, the
  hall's walls slanting out to meet each one with no gap or step?
- [ ] **[MUST]** Can you walk every room and every hall, through every doorway?
- [ ] **[SHOULD]** Does a dome read as a dug cavern roof, not a dent?

## 406.2 A goblin warren's wide doorways and flat roofs (seed 1)

Walk the goblin warren. Look at **room_3**'s doorways and the halls behind them.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_3)

- [ ] **[MUST]** Is each doorway clearly wider than the hall behind it (about one and a half
  times)?
- [ ] **[MUST]** Do the hall's walls meet the doorway's sides closed, with no gap of sky or a
  thin black line?
- [ ] **[MUST]** Are the roofs as flat as before (no domes)?
- [ ] **[SHOULD]** Does every doorway still keep some wall between it and the room's corner?

## 406.3 A gnoll warren's uneven roofs (seed 1)

Walk the gnoll warren. Look up in **room_2** and **room_5** (the throne room).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=gnoll&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** Does the roof rise and fall across each room, not lie flat?
- [ ] **[MUST]** Is there still headroom everywhere you can walk?
- [ ] **[SHOULD]** Do the stalactites still hang from the roof, none reaching the floor?

## Known, not this step

- Step 394's door reading on the built mesh does not see a doorway wider than its hall: it reads
  where the hall meets the room's floor, which is the hall's own width. So on that reading our
  doors stay about 3 to 3.7 bodies wide; on the wall itself they are the race's width.
- Sarnaks and giants build most of their links as stairs, framed doors and seams, which keep
  their old doors, so fewer than half of their doorways are widened.
- Frogloks' and sarnaks' roofs read less uneven than stock's: a third of their rooms are built
  boxes with flat roofs, and low rooms keep two bodies of headroom.

<details>
<summary>Reference</summary>

- The change: `DOOR_WIDTH_H`, `CEILING`, `VARIED_FALL`, `VARIED_SCALE_H`, `DOME_CHANCE` and
  `DOME_FALL` in [`generators/semantics.py`](../../generators/semantics.py); `door_flare`,
  `door_flares`, `_mouth_draws`, `room_mouths` and `room_doors` in
  [`generators/geometry.py`](../../generators/geometry.py) (each jamb half the race's width
  less the hall's, 15 % either way, on the Outline's vertex grid, keeping step 391's corner
  share, and the door's flare capped so it keeps it); `add_relief`'s `dome` and `DOME_REACH` in
  [`generators/outline.py`](../../generators/outline.py); `_race_roof` in
  [`generators/wall_styles.py`](../../generators/wall_styles.py).
- Seed 1 as built: the ogre warren's widened doorways are 4.5 to 4.9 H, its halls 3 H; room_0,
  2, 5, 6, 8, 9 and 11 draw a dome (0.40 to 0.54 of the room's height at the walls), the low ones
  held to two bodies of headroom. The goblin warren's doorways are 3.8 to 4.9 H (narrower ones held
  back from a corner); the gnoll warren's 3.9 to 4.2 H, every room's roof falling 0.77 to 0.98 of its height at most.
- 406.3 re-checked on master 44c60df (2026-12-14), the roof read from the built mesh (the
  ceiling's down-facing faces over each room's floor, a 6 u grid): room_3's roof is flat over
  all but one edge, and the throne room is room_5, so the test looks at room_2 and room_5.
  room_2 (48 u high) falls to about a third of its height toward its south-west corner;
  room_5 (60 u) has a lower trough across the middle and a low patch on its west side, 0.68 to
  1.0 of its height. Floor to roof is at least 13 u (two gnoll bodies) in both.
- 406.1 re-checked on master c26b8aec (2026-12-14), the build through the server (validated in
  one attempt), the roof read from the built mesh (the ceiling's down-facing faces over each
  room's outline, a 4 u grid, binned by distance from the nearest wall over the farthest): the
  throne room is room_5, not room_8. The median roof over the floor, by the walls (under 0.15 of
  the way in) against the middle (past 0.6): room_5 55 u against 90 (0.61), room_2 46 against
  66 (0.69), room_8 24 against 33 (0.74), each rising steadily inward. room_6 is nearly flat
  (58 against 66, 0.88; its three doors are stairs, so none widens) and room_11's one door is a
  pit stair, so the test looks at room_5, room_2 and room_8 instead. Doorways
  (`door_flares` on the build's spec): room_5's three (corr_2, corr_6 ramp, corr_7) and
  room_8's one (corr_12 ramp) are 4.6 to 4.9 H on 3 H halls; room_2's corr_4 and corr_8 4.7 and
  4.8 H, its stair tower corr_10 3 H. room_9 (0.70) and room_11 (0.72) are domed too; room_0
  reads flat on the mesh (0.99), though its roof draws a dome.
- The measures are step 394's, on the built mesh, over seeds 1-20, moderate, 12 rooms, each
  race's home theme: the task commits hold the before and after tables against stock.

</details>
