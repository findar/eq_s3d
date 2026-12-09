# Step 377: Light balance

[Step 377](../pillars/P-5-look-and-feel/slices/S-377-light-balance/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-377-Req-1](../pillars/P-5-look-and-feel/slices/S-377-light-balance/requirements.md#s-377-req-1),
[S-377-Req-2](../pillars/P-5-look-and-feel/slices/S-377-light-balance/requirements.md#s-377-req-2) and
[S-377-Req-3](../pillars/P-5-look-and-feel/slices/S-377-light-balance/requirements.md#s-377-req-3). It comes from your
look at [349.3](S-349-prop-facing.md#3493-the-fortresss-guard-stool-and-throne): "we have too many braziers in room4".
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-377-light-balance/cards/03-look.md)).

## What changed

**Fewer lights in the rooms.** A plain dungeon room had about twice the lights a room in the real dungeons has. Its
torches and braziers are now cut to about the real share: about one Prop in five in a room is a light. The boss's two
braziers stay as they were.

**Lit corridors.** In the real dungeons most of the torches hang in the corridors, not the rooms. Ours now do too.
A corridor gets torches spaced along its walls by how big it is, never closer together than the real ones. The long
entry tunnel had no torches before (the torch we picked hung higher than its walls); now it is lit.

**Things in the corridors.** The real corridors hold more than half of a dungeon's Props: rocks, bones, a stool or a
bench, a barrel, webs and chains on the walls. Ours held only torches. Now they hold these too, along the sides, so the
middle of the corridor stays clear to walk.

**More in the rooms instead.** Where a light came out of a room, other things went in: webs on the walls, a rock or
some bones, and more tables with cups and plates on them.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

## 377.1 The fortress throne room

The fortress of [349.3](S-349-prop-facing.md#3493-the-fortresss-guard-stool-and-throne). Its throne room is
**room_4**. Before, it had three braziers and two torches. Now it has two braziers and one torch.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_4, does the room no longer read as a row of braziers?
- [ ] **[MUST]** Is room_4 still lit well enough to see the throne and the boss's spot?
- [ ] **[SHOULD]** Walk the corridors. Are they lit by torches along their walls, not dark?

## 377.2 A plain dungeon

A plain dungeon. Its rooms hold fewer lights than before (seven in all, nine before), and its corridors hold six
torches (two before) and things along their sides: stools, benches, barrels, rocks, webs and chains. The long entry
tunnel has three torches, a barrel, a bench, two chains, a rock and a web.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&decor=normal&seed=1&generate=1)

- [ ] **[MUST]** Do the rooms look lit about like a real EverQuest dungeon's, not lit with a light on every wall?
- [ ] **[MUST]** Walk the entry tunnel and each corridor. Are they lit, with torches spread along them?
- [ ] **[MUST]** Do the corridors' rocks, stools, barrels and benches stand along the sides, leaving the middle clear
      to walk?
- [ ] **[SHOULD]** Do the webs and chains on the corridor walls look like they belong there?
- [ ] **[SHOULD]** In room_1 and room_3, do the tables have a cup or a plate on them?

## Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The counts come from builds read back by the
  survey, not from looking.
- **Cities and outdoor dungeons are as before.** Their corridors keep only their torches. A city corridor can still
  miss its torches where the torch hangs higher than the walls; fixing that would put a city's light share over its
  band, so it waits for a city light pass.
- **A room with a room type** (a themed dungeon's barracks, forge, shrine) has fewer lights too, but no extra webs or
  rocks in their place.

## Reference

<details>
<summary>Measurements</summary>

Dungeon Normal, seeds 0-80, every build read back and measured by the decor survey's own code
(`scripts/decor_survey.py` `measure_zone`), at the committed dice and three re-draws (salts a, b, c). Stock is the 15
dungeon-style stock zones. Bands are design finding 1's (`tests/test_decor_bands.py`).

| Measure | Stock | Before | After | Band |
|---|---|---|---|---|
| Room lights, share of room Props | 0.225 | 0.40-0.42 | 0.21-0.23 | |
| Corridor lights per 1000 u² of corridor floor | 0.252 | 0.18-0.20 | 0.22 | |
| Corridor Props per 1000 u² of corridor floor | 0.683 | 0.29-0.32 | 0.67-0.72 | |
| Light share (median zone) | 0.336 | 0.47-0.50 | 0.26-0.28 | 0.21-0.45 |
| Props per room (median) | | 3.40-4.00 | 4.00-4.40 | 3.60-7.04 |
| Wall mount | | 0.36-0.38 | 0.32 | 0.26-0.37 |
| Floor mount | | 0.57-0.60 | 0.61-0.62 | 0.50-0.65 |
| Raised | | 0.00-0.03 | 0.04-0.05 | 0.03-0.07 |
| Containers | | 0.10-0.11 | 0.08-0.09 | 0.03-0.10 |
| Furniture | | 0.07-0.08 | 0.12-0.14 | 0.09-0.15 |
| Debris | | 0.27-0.28 | 0.46-0.48 | 0.20-0.57 |

Fortress seed 2 room_4: 3 braziers and 2 torches before, 2 braziers and 1 torch after. Dungeon seed 1: room lights 9
before, 7 after; corridor lights 2 before, 6 after, with 13 other corridor Props (none before).

</details>
