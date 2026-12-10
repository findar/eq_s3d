# Step 397: Race height and finish

[Step 397](../pillars/P-5-look-and-feel/slices/S-397-race-height-finish/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-397-Req-1](../pillars/P-5-look-and-feel/slices/S-397-race-height-finish/requirements.md#s-397-req-1)
and [S-397-Req-2](../pillars/P-5-look-and-feel/slices/S-397-race-height-finish/requirements.md#s-397-req-2).
It is the first build step of the race build profile
([P-5-274](../pillars/P-5-look-and-feel/OPEN.md#p-5-274); step 394's
[profile values](../pillars/P-5-look-and-feel/slices/S-394-race-homes/design.md#profile-values-step-395)).
You chose to lower rooms part way to stock, about 3 times a body's height, and then look.
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-397-race-height-finish/cards/03-look.md)).

## What changed

Every race used to build rooms of the same height for its size: a goblin's rooms were as tall
for a goblin as a gnoll's were for a gnoll, and a medium room stood 5 bodies tall. Now each race
has its own room height, taken from the stock zones it lives in. Goblins, humans and lizardmen
build low rooms, about 3 bodies tall; gnolls build tall ones, about 5 and a half; giants the
tallest. Big rooms are still taller than small ones.

Each race's walls also lean toward how its stock homes are built: goblin walls rougher, froglok
and lizardman walls squarer, giant walls a little less square than before. Goblins and gnolls no
longer build the very same dungeon for a seed.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 397.1 A goblin warren (seed 1)

Walk the goblin warren. Its rooms should feel low and cramped for a goblin, like Runnyeye, with
rough, uneven walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Are the rooms lower than before, without any room feeling like a crawlspace?
- [ ] **[MUST]** Are most walls rough rock, not square stone?
- [ ] **[MUST]** Can you walk every room and every hall, up and down every ramp and stair?
- [ ] **[SHOULD]** Do the big rooms still stand taller than the small ones?

## 397.2 A human fortress (seed 1)

Walk the human fortress. Its rooms should be lower than before, closer to Befallen or Unrest,
with square, built walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Are the rooms lower than before, and still roomy enough for a human?
- [ ] **[MUST]** Are most walls square, built stone?
- [ ] **[MUST]** Can you walk every room and every hall, up and down every ramp and stair?
- [ ] **[SHOULD]** Do stairs between floors still look like real flights, not stubs?
- [ ] **[SHOULD]** Where a room has a raised dais, is it a low one you can stand on without
  your head near the ceiling?

## 397.3 A gnoll warren next to the goblin one (seed 1)

Build the same seed with gnolls. It should be a different dungeon from the goblin one, with
taller rooms.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=gnoll&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Is this a different dungeon from [397.1](#3971-a-goblin-warren-seed-1)?
- [ ] **[SHOULD]** Do its rooms feel taller for a gnoll than the goblin's do for a goblin?

## Known, not this step

- Humans have no wall lean of their own yet: a dungeon with no race is not always built by
  humans (a cave with no race is rough rock), so the human's square walls wait for the human
  builder race. A fortress is square through its theme already.
- Giant walls lean to 6 until [P-5-279](../pillars/P-5-look-and-feel/OPEN.md#p-5-279) picks.

<details>
<summary>Reference</summary>

- The change: `ROOM_HEIGHT_CENTRE` in [`generators/semantics.py`](../../generators/semantics.py)
  puts each race's medium room at its profile height; each Size_Class step is still x1.41, kept
  inside the 2.5-10 H band (a human's tiny and small rooms stand at 2.5 H, the corridors'
  height). The dragon keeps 5 H, where every race stood before. The finish peaks are the
  `[races]` tables in [`rules/rooms/scales.toml`](../../rules/rooms/scales.toml): goblin 3 to
  2, kobold 1 to 3, froglok and lizardman 6 to 7, ogre 2 to 3, giant 8 to 6; gnoll, troll and
  sarnak already sat at their values.
- Measured over seeds 1-20, moderate, 12 rooms, each race's home theme (human: no theme), from
  the spec. Median room height in H, before then after (the profile in brackets): human 5.00
  then 3.00 (3.0); goblin 4.00 then 2.50 (3.0); gnoll 4.00 then 4.40 (5.5); kobold 4.00 then
  2.96 (3.7); troll and ogre 4.00 then 3.68 (4.6); froglok 5.25 then 3.46 (3.3); lizardman 5.75
  then 3.45 (3.0); sarnak 4.75 then 4.18 (4.4); giant 4.75 then 6.17 (6.5). The warren races sit
  under their centre: the warren's room types are low (ceiling x0.8) and its rule set grows
  more small rooms.
- Finish draws, rough / hewn / built, before then after: goblin 0.90/0.09/0.01 then
  0.93/0.07/0.00; kobold 0.97/0.03/0.00 then 0.90/0.10/0.00; ogre 0.93/0.06/0.00 then
  0.90/0.10/0.00; froglok 0.16/0.39/0.45 then 0.14/0.30/0.56; lizardman 0.13/0.27/0.60 then
  0.12/0.24/0.64; giant 0.07/0.11/0.81 then 0.08/0.24/0.68; human, gnoll, troll and sarnak
  unchanged (0.45/0.17/0.38, 0.90/0.09/0.01, 0.90/0.09/0.01, 0.09/0.23/0.68).
- Daises, graph dramatic 21 rooms, seeds 0-19 (before the step, after lower rooms, after the
  low dais): fortress 37, 18, 38; temple 87, 74, 90; tomb 81, 64, 83; warren 10, 8, 13;
  mine_delve 6, 0, 8; cave 6, 5, 8. A dais keeps 1.5 H over it and rises 0.85 H, or less in a
  low room, down to 0.5 H (`MIN_HEAD_H`, `DAIS_LOW_H` in
  [`generators/room_layouts.py`](../../generators/room_layouts.py)).
- Goblin and gnoll drew the same zone for all 20 seeds before; now for none.
- The gate over the same 200 draws, before and after: quality 200 of 200; walk 196 of 200,
  the same four failing the same way ("no floor through the frame": kobold 4 and 18, ogre 8,
  froglok 18), so not from this step.

</details>
