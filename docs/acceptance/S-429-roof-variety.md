# Step 429: Roof variety

[Step 429](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-429-Req-1](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/requirements.md#s-429-req-1) and
[S-429-Req-2](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/requirements.md#s-429-req-2)
([P-5-348](../pillars/P-5-look-and-feel/OPEN.md#p-5-348)). It follows
[step 418](S-418-no-block-roofs.md). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/cards/03-look.md)).

## What changed

Froglok and sarnak rooms with shaped walls now have roofs shaped like the ones in Guk and
Chardok. The roof is highest near the middle of the room. It slopes down toward one side, and
down toward the two far ends of the room. It is one smooth slope, with no blocks, no steps and
no bumps. Over each doorway the roof stays up, and it slopes up to meet the doorway.

Before, these roofs went up and down in small random bumps, and they stayed high all the way
from each door to the middle of the room. Plain square rooms still have one flat roof. Gnolls,
goblins, kobolds, lizardmen, trolls, ogres, giants and dungeons with no race are not changed.

The tests check the numbers (how much the roofs vary, that nothing steps, that the other races
build the same). Only you can say if the roofs look hand-made.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test. Look up as you walk, and walk the whole room: the roof is what this step is about.

## 429.1 A froglok cave room (seed 8, room_2)

This tests whether a froglok rock room's roof reads like Guk's: a smooth roof that leans and
dips, not flat and not bumpy. Go to **room_2**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=8&generate=1&focus=room_2)

- [ ] **[MUST]** Is the roof one smooth slope, with no blocks, steps or thin walls hanging down?
- [ ] **[SHOULD]** Does the roof lean down toward one side and the far ends, like a cave someone dug?
- [ ] **[SHOULD]** Does it look like a room from Guk?

## 429.2 Froglok rooms that had thin strips (seed 33, room_7 and room_11)

This tests whether the roof meets the walls well. In [step 418](S-418-no-block-roofs.md) the
roof of **room_11** came down to a wall in a thin strip. Go to **room_7**, then **room_11**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=33&generate=1&focus=room_7)

- [ ] **[MUST]** In both rooms, does the roof meet the walls without a thin strip of roof hanging low?
- [ ] **[MUST]** Does the roof rise to meet every doorway, with the top of the door whole?
- [ ] **[SHOULD]** Do the two rooms' roofs lean different ways, so they don't look stamped out?

## 429.3 A sarnak fortress's tall rooms (seed 1, room_2 and room_6)

This tests whether a sarnak room's roof reads like Chardok's: low over much of the room, rising
to a high part. Go to **room_2**, then **room_6**. **room_1**, the square hub, keeps a flat roof.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** In room_2 and room_6, is the roof smooth, with no blocks, steps or upright edges?
- [ ] **[SHOULD]** Does each roof slope from a low side up to a high part, like Chardok?
- [ ] **[SHOULD]** Does the low part still feel roomy enough for a sarnak?

## 429.4 A sarnak great hall (seed 3, room_6)

This tests a big stone hall. Its walls are masonry, and its roof is very tall. Go to **room_6**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1&focus=room_6)

- [ ] **[MUST]** Is the roof smooth, with no blocks or steps?
- [ ] **[SHOULD]** Does a sloping roof look right over these stone walls, or should a masonry hall's roof stay flatter?

## Known, not this step

- About a third of sarnak rooms are plain square rooms with one flat roof. Because of them,
  sarnak roofs still vary less than Chardok's when you count every room; the numbers are in the
  slice's [archive](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/archive.md).

<details>
<summary>Reference</summary>

- The change: `outline.shaped_fall` and `outline._ceiling_pins` in
  [`generators/outline.py`](../../generators/outline.py), drawn for the races in
  `semantics.SHAPED_FALL` ([`generators/semantics.py`](../../generators/semantics.py)) by
  `wall_styles._race_roof` ([`generators/wall_styles.py`](../../generators/wall_styles.py)).
- Look zones (moderate, 12 rooms, home theme): froglok 8 and 33 `sunken_ruin`, sarnak 1 and 3
  `fortress`. The stock measures, and the spread, shape and thin-strip counts before and after,
  are in the task 1 commit (`Task: S-429-roof-variety/1`).

</details>
