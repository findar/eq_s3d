# Looks waiting on you

The one running list of looks: every look still waiting on you, and nothing else. A look is here
only for how something reads (shape, texture, light, does it look hand-made) or for a question no
test can answer (the RoF2 client, a design choice). A fact a test can prove gets a test instead.

This list is pruned all the time. A look leaves once it passes, or once later work replaces or
supersedes it: a later step that redoes the same thing, or a failure that became an open item or
a fix with its own look. The looks that left are in git history. How a look is written, and how
to run one, is in the [README](README.md#how-to-write-a-look).

Highest value first: graph layout, then rooms, then surfaces, then decor. Each test keeps its
number (429.4 is step 429's fourth test). Answer each check with yes or no.

## Contents

- [Graph layout](#graph-layout)
  - [Step 369: Entry turns](#step-369-entry-turns): 369.2, 369.3, 369.4
  - [Step 42: Entrance gap](#step-42-entrance-gap): 42.1, 42.3
- [Rooms](#rooms)
  - [Step 436: Pillar height and one wall](#step-436-pillar-height-and-one-wall): 436 (to come)
  - [Step 429: Roof variety](#step-429-roof-variety): 429.1, 429.2, 429.3, 429.4
  - [Step 428: Doorway frames](#step-428-doorway-frames): 428.1, 428.2, 428.3, 428.4
  - [Step 427: Sunken aisle and bare dais rooms](#step-427-sunken-aisle-and-bare-dais-rooms): 427.1, 427.2, 427.3, 427.4
  - [Step 426: Dais rooms read important](#step-426-dais-rooms-read-important): 426.1, 426.2
  - [Step 406: Door width and ceiling](#step-406-door-width-and-ceiling): 406.1, 406.3
  - [Step 404: Hewn raised floor](#step-404-hewn-raised-floor): 404.1
  - [Step 401: Size mix and door places](#step-401-size-mix-and-door-places): 401.1
- [Surfaces and light](#surfaces-and-light)
  - [Step 435: Wall texture strip](#step-435-wall-texture-strip): 435.1, 435.2, 435.3
  - [Step 431: Material test zone](#step-431-material-test-zone): 431.1, 431.2, 431.3
  - [Step 419: Painted lava](#step-419-painted-lava): 419.1, 419.2
  - [Step 62: District looks](#step-62-district-looks): 62.1
  - [Step 54: District purposes](#step-54-district-purposes): 54.1
- [Decor and Sites](#decor-and-sites)
  - [Step 53: Wilderness sites](#step-53-wilderness-sites): 53.1, 53.2
- [The page and the map](#the-page-and-the-map)
  - [Step 417: Rule editor](#step-417-rule-editor): 417.1, 417.2, 417.3
  - [Step 378: District fill](#step-378-district-fill): 378.1
- [In the RoF2 client](#in-the-rof2-client)
  - [Step 364: Zone-in marker](#step-364-zone-in-marker): 364.3
  - [Step 363: Entry light](#step-363-entry-light): 363.4
  - [Step 349: Prop facing](#step-349-prop-facing): 349.2
  - [Step 346: Entryways](#step-346-entryways): 346.4
  - [Step 340: Hidden wall ends](#step-340-hidden-wall-ends): 340.4
  - [Step 326: Zone walls build](#step-326-zone-walls-build): 326.1, 326.2, 326.3
  - [Step 242: Ladder model](#step-242-ladder-model): 242.1, 242.2, 242.3, 242.4
  - [Step 224: Sharp pixels](#step-224-sharp-pixels): 224.1
  - [Step 126: Stair follow-ups](#step-126-stair-follow-ups): 126.1, 126.2, 126.3
  - [Step 105: Door fit](#step-105-door-fit): 105.1, 105.2
  - [Step 102: Stair labels](#step-102-stair-labels): 102.2
  - [Step 90: Stair maps](#step-90-stair-maps): 90.2
  - [Step 84: Zone row and doors](#step-84-zone-row-and-doors): 84.1, 84.2
  - [Step 79: Floor fingers](#step-79-floor-fingers): 79.2
  - [Step 55: Door models](#step-55-door-models): 55.1, 55.2, 55.3
  - [Step 47: The zone row](#step-47-the-zone-row): 47.1, 47.2
- [Questions for you](#questions-for-you)
  - [Step 372: Rule features](#step-372-rule-features): 372.1
  - [Step 347: Design review](#step-347-design-review): 347.1, 347.2, 347.3, 347.4, 347.5, 347.6
  - [Retire the looks a test proves](#retire-the-looks-a-test-proves): 30 rows

## Graph layout

How the rooms and passages join: the highest layer, so these come first.

### Step 369: Entry turns

[Step 369](../pillars/P-7-engaging/slices/S-369-entry-turns/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-369-Req-1](../pillars/P-7-engaging/slices/S-369-entry-turns/requirements.md#s-369-req-1) and
[S-369-Req-2](../pillars/P-7-engaging/slices/S-369-entry-turns/requirements.md#s-369-req-2). It comes from
[P-7-155](../pillars/P-7-engaging/OPEN.md#p-7-155).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-369-entry-turns/cards/03-look.md)).

#### What changed

Every entryway took the same few turns ([step 364](#step-364-zone-in-marker)), though the turns
can be rearranged. So the route now varies.

- **The entryway takes more shapes.** Before, the passage from the zone-in to the first room was always a **Z** or an
  **L**. Now it can also be **straight**, a **U** (out, across, and back), or **winding** (three turns). They come
  about as often as in the real dungeons ([the survey](../pillars/P-7-engaging/slices/S-346-entryways/design.md#what-stock-does)):
  out of 34, L 11, straight 9, Z 8, winding 5, U 1.
- **The legs vary.** A Z's two ends are no longer the same length, and a U's or a winding one's legs are drawn too.
- **The corners are not always square.** Some corners are cut across: the passage turns by about 50 to 85
  degrees at one end of the cut and eases round the rest of the way at the other, the way many stock passages bend. A winding one always has one
  sharper-looking bend of 45 to 60 degrees. Cave passages keep the bends their rough walls give them.
- **Everything else is the same:** the dead end behind you, the zone line in it, where you land, and the light.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate
height. Click **Map** to see the passage: it is the thin corridor that leaves the green entrance room `room_0` and
ends in a dead end with the **zone in** ring. Then fly into it in 3D.

#### 369.2 A straight entryway

Seed 3: before this step an L. Now a short straight passage off `room_0`'s west wall, about 127 u long.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** On the **Map**, is the passage straight, from `room_0` to its dead end?
- [ ] **[MUST]** In 3D, is the dead end a solid wall?
- [ ] **[SHOULD]** Does it look like a short hand-made way in (like Befallen's), not a stray stub?

#### 369.3 A giant's entryway

Seed 2001 (raced, fortress:giant + warren:goblin): before this step a Z. Now a wide L off `room_0`'s west wall, out
about 321 u, a cut corner (it eases about 19 degrees, then turns about 71), then about 273 u to the dead end.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2001&generate=1)

- [ ] **[MUST]** On the **Map**, does the wide passage leave `room_0` and turn once, at a slant, to a dead end?
- [ ] **[MUST]** In 3D, is the slanted corner as wide and tall as the rest of the passage?
- [ ] **[SHOULD]** Does it still feel sized for giants?

#### 369.4 Walk in, in the game

- The link: build the zone from the 369.1 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** When you zone in, are you in the passage, near its dead end?
- [ ] **[MUST]** Walk to `room_0`. Do you get round the cut corner without getting stuck or sliding?
- [ ] **[SHOULD]** Do the walls at the corner block you (you can't walk through them)?

#### Known, not this step

- A cave's passage takes its shape from this step, but its bends from its rough walls, not from these cuts.
- Stock passages sometimes climb, have a door, or are taller; ours are still level and corridor height
  ([step 346 follow-ups 3 to 5](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

<details>
<summary>How it works and what the tests check</summary>

- The shapes and their draws: [`generators/layout.py`](../../generators/layout.py) `_add_entryway`, `_entry_plan`,
  `_entry_cor` and the `ENTRY_*` constants, all from the zone's own salted `:entry` rng, so no other draw moves.
- The corners: `CorridorSpec.turns` in [`generators/zone_spec.py`](../../generators/zone_spec.py), each corner as an
  offset from the passage's start and how far its bend is cut.
- The route and the built line: [`generators/routing.py`](../../generators/routing.py) `corridor_route` (square legs
  through the corners) and `entryway_line` (the cut bends), which `built_line` hands to the mesh, the map and the walk.
- The sidecar's `layout.entryway` now also lists `turns` (the line's, in degrees).
- Tests: [`tests/test_entryway.py`](../../tests/test_entryway.py).

| Seed | Build | Entryway (sidecar), before and after |
|---|---|---|
| 1 | graph, moderate, 12 | Z off `room_0` S (93, 78, 93 u); now L off `room_0` S, legs 123.2 and 116.0 u, turns -10.2, -79.8 deg |
| 3 | the same | L off `room_0` W; now straight off `room_0` W, 126.8 u |
| 2001 | the same, fortress:giant + warren:goblin intrusion | Z off `room_0` W; now L off `room_0` W, legs 321.2 and 272.7 u, turns -18.6, -71.4 deg, 66 u wide |

Measured through `generate_validated` (the walk gate with corridor continuity, rof2check) over graph moderate 12
seeds 1-40, the raced build seeds 2001-2010 and the cave theme seeds 1-40, before and after this step. A turn counts
at 45 degrees or more, as in the stock survey; a "turn sequence" is the passage's turns in order, signed, to the
nearest 15 degrees, along the line the player walks (a cave's as its walls wound it).

| | Plain, 1-40 | Raced, 2001-2010 | Cave, 1-40 |
|---|---|---|---|
| Entryways, before and after | 40 and 40 | 10 and 10 | 34 and 34 (the same 6 builds have none) |
| Shapes before | Z 19, L 21 | Z 5, L 5 | Z 15, L 19 |
| Shapes after | L 14, Z 10, straight 9, winding 4, U 3 | straight 4, L 3, Z 2, winding 1 | L 14, straight 8, Z 7, winding 4, U 1 |
| With a cut bend | 22 | 4 | 19 (24 wound by their walls) |
| Distinct turn sequences, before and after | 10 and 22 | 3 and 6 | 14 and 18 |
| The most common, after | 7 of 40 (straight) | 4 of 10 (straight) | 6 of 34 (straight) |
| Length after | 74.9 to 269.1 u, median 182.2 | 218.0 to 926.9 u, median 604.7 | 74.9 to 269.1 u, median 186.6 |
| Built first try, before and after | 40 and 40 | 10 and 10 | 40 and 40 |
| Rooms reached, corridors continuous, rof2check | all, before and after | all | all |
| Safe point in a room | 0 | 0 | 0 |

</details>

</details>

### Step 42: Entrance gap

[Step 42](../pillars/P-7-engaging/slices/S-42-entrance-gap/tasks.md) is part of [P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md).

#### What changed

An outdoor dungeon's way in used to sit close to the edge of the zone. There was only a short strip of ground in front
of it, and a player zoned in right next to the door. Now there is a wide stretch of open, walkable ground between the
way in and the edge, about as much as in the stock EverQuest zones that hold a dungeon. The player now zones in out on
that ground (at the **Spawn**) and walks up to the way in, as in a stock zone.

To make room, the zone around a hill is a bit bigger than before (most are one or two cells wider). The dungeon itself
is the same; it just sits further from the edge.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

The viewer does not mark the Spawn. Each test says where it is: out on the open ground, on the way-in side, near the
middle of that side. Fly there first, then walk to the way in.

#### 42.1 A small dungeon gets a long walk up

A small human dungeon of 5 rooms, with dramatic height. Its way in is a small cave mouth in a cliff on your **right**
(east). Before, the cliff stood a short hop from the zone's edge and the player zoned in almost at the door. Now there
is a wide, open field in front of the cliff, and the Spawn is out near the far side of it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&room_count=5&verticality=dramatic&seed=1&generate=1)

- [ ] **[MUST]** Stand at the Spawn (east side, near the middle, close to the edge). Can you see the cliff and its cave
      mouth from there, and walk straight to it without jumping or climbing?
- [ ] **[MUST]** Does the walk feel like an approach (a short trip across open ground), not a step to the door?
- [ ] **[MUST]** Is there plenty of open ground between the cave mouth and the zone's edge behind you, with no cliff,
      lava or wall in the way?

#### 42.3 A giant's big dungeon, way in set back from the edge

A giant dungeon of 30 rooms, with normal height. This is the same zone as
[step 40's test 40.4](../pillars/P-7-engaging/slices/S-40-levels/tasks.md). Its way in is still a tall cave
mouth in the cliff on your **left** (west). Before, the cliff stood close to the west edge and the Spawn was almost at
its foot. Now there is a long, open approach. This build takes about half a minute.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&dungeon_race=giant&room_count=30&seed=3&generate=1)

- [ ] **[MUST]** From the Spawn (west side, near the middle), walk to the cave mouth. Is it a real walk across open
      ground, with the cliff in view the whole way?
- [ ] **[MUST]** Is the way in still a tall cave mouth with solid rock over it, as in step 40?
- [ ] **[SHOULD]** Does the open ground in front of the cliff look natural (gentle hills), not a flat strip cut out
      of the land?

#### Known, not this step

- **A hill with no mountain behind its way in keeps the old gap.** The way in moves away from the edge only when the
  zone has a mountain on the far side to make room. A zone with none keeps the hill in the middle, as before. None of
  the 450 builds measured for this step had one. It is a follow-up in
  [step 42's archive](../pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md#follow-ups).
- **Small hills get the same zone size.** A small or medium human hill now always gets a zone at least 1800 u across,
  so those two Sizes now give the same zone. It is a follow-up in
  [step 42's archive](../pillars/P-7-engaging/slices/S-42-entrance-gap/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D viewer yet.**

<details>
<summary>Reference</summary>

<details>
<summary>Request bodies and measurements</summary>

Tests 42.1 to 42.5 are cases a to e below.

Every build ran through `/api/generate`, one at a time: rule planner, no API key, `EQ_PATH` = `F:\everquest_rof2`,
branch `agent/s42` at `cb44a47`, port 8055. Each case is a Controls request with only the fields shown; every other
control is at its default. The bodies, exactly as sent:

| Case | Request body |
|---|---|
| a | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 5, "verticality": "dramatic"}, "seed": 1}` |
| b | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "room_count": 8, "verticality": "dramatic"}, "seed": 15}` |
| c | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 30}, "seed": 3}` |
| d | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "dragon", "room_count": 12}, "seed": 3}` |
| e | `{"mode": "controls", "controls": {"zone_type": "outdoor_dungeon", "dungeon_race": "giant", "room_count": 12, "verticality": "dramatic"}, "seed": 2}` |

Each passed the gate and the Format_Checker on its first build, with no warnings. Seeds are not swapped; a, c and e
are step 40's cases a, d and b.

The **gap** is the open ground from the portal straight out to where the ground first rises steeper than 40° (the
Rim's foot), along the portal's row. **Spawn to way in** is the straight distance from the Spawn to the opening's
centre. Stock's targets ([task 1](../pillars/P-7-engaging/slices/S-42-entrance-gap/cards/01-survey.md), the `entrance_gap`
block in `styles/outdoor.json`): the gap is 352 u and the walk from the arrival is 708 u, the medians of 86 ways in to
stock's outdoor dungeons. "Before" is base `4da01f7`, measured from the same request's plan.

| Case | Build | Time | Polygons | Way in | Opening, w × h | Zone (u) | Spawn (x, y, z) | Gap, before → now | Spawn to way in, before → now |
|---|---|---|---|---|---|---|---|---|---|
| a | `gen_1796025716_10c81b` | 4.5 s | 11,028 | cliff opening E | 74 × 85 | 1800 × 2400 (was 1200 × 1800) | (800, 180, −1) | 160 → **800** | 216 → **781** |
| b | `gen_1796025721_89d091` | 3.4 s | 13,294 | cliff opening W | 57 × 34 | 1800 × 2400 (was 1500 × 2100) | (−640, 180, −11) | 160 → **480** | 128 → **424** |
| c | `gen_1796025724_09acb9` | 32.2 s | 157,256 | cliff opening W | 249 × 185 | 7800 (was 7500) | (−3640, 360, −9) | 160 → **480** | 161 → **424** |
| d | `gen_1796025756_1cb63e` | 11.7 s | 66,300 | cliff opening W | 237 × 177 | 5100 (was 4800) | (−2290, 270, −7) | 160 → **480** | 625 → **772** |
| e | `gen_1796025768_3bc5eb` | 11.9 s | 68,560 | Mouth W | 134 × 123 (was 134 × 89) | 5100 (was 4800) | (−2290, 270, 2) | 360 → **480** | 382 → **477** |

The way in keeps its kind and opening size in every case; only e's Mouth grew taller. Over 450 plans (human, giant
and dragon at 5, 12 and 30 rooms, 50 seeds each) the gap went from 140–980 u (median 300) to 420–1300 u (median 620),
none under 352 u, and the Spawn to way in from 122–1032 u (median 378) to 349–1309 u (median 616), with no way in
changing kind.

</details>

</details>

## Rooms

Each room's shape, roof, floor and doorways.

### Step 436: Pillar height and one wall

[Step 436](../pillars/P-5-look-and-feel/slices/S-436-pillar-height-one-wall/tasks.md) is in flight.
Its tests come here with its acceptance task (task 3): a room with pillars standing taller, and
one dungeon keeping one wall material. Nothing to look at yet.

### Step 429: Roof variety

[Step 429](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-429-Req-1](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/requirements.md#s-429-req-1) and
[S-429-Req-2](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/requirements.md#s-429-req-2)
([P-5-348](../pillars/P-5-look-and-feel/OPEN.md#p-5-348)). It follows
[step 418](../pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/tasks.md). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-429-roof-variety/cards/03-look.md)).

#### What changed

Froglok and sarnak rooms with shaped walls now have roofs shaped like the ones in Guk and
Chardok. The roof is highest near the middle of the room. It slopes down toward one side, and
down toward the two far ends of the room. It is one smooth slope, with no blocks, no steps and
no bumps. Over each doorway the roof stays up, and it slopes up to meet the doorway.

Before, these roofs went up and down in small random bumps, and they stayed high all the way
from each door to the middle of the room. Plain square rooms still have one flat roof. Gnolls,
goblins, kobolds, lizardmen, trolls, ogres, giants and dungeons with no race are not changed.

The tests check the numbers (how much the roofs vary, that nothing steps, that the other races
build the same). Only you can say if the roofs look hand-made.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test. Look up as you walk, and walk the whole room: the roof is what this step is about.

#### 429.1 A froglok cave room (seed 8, room_2)

This tests whether a froglok rock room's roof reads like Guk's: a smooth roof that leans and
dips, not flat and not bumpy. Go to **room_2**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=8&generate=1&focus=room_2)

- [ ] **[MUST]** Is the roof one smooth slope, with no blocks, steps or thin walls hanging down?
- [ ] **[SHOULD]** Does the roof lean down toward one side and the far ends, like a cave someone dug?
- [ ] **[SHOULD]** Does it look like a room from Guk?

#### 429.2 Froglok rooms that had thin strips (seed 33, room_7 and room_11)

This tests whether the roof meets the walls well. In [step 418](../pillars/P-5-look-and-feel/slices/S-418-no-block-roofs/tasks.md) the
roof of **room_11** came down to a wall in a thin strip. Go to **room_7**, then **room_11**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=froglok&layout=graph&verticality=moderate&room_count=12&seed=33&generate=1&focus=room_7)

- [ ] **[MUST]** In both rooms, does the roof meet the walls without a thin strip of roof hanging low?
- [ ] **[MUST]** Does the roof rise to meet every doorway, with the top of the door whole?
- [ ] **[SHOULD]** Do the two rooms' roofs lean different ways, so they don't look stamped out?

#### 429.3 A sarnak fortress's tall rooms (seed 1, room_2 and room_6)

This tests whether a sarnak room's roof reads like Chardok's: low over much of the room, rising
to a high part. Go to **room_2**, then **room_6**. **room_1**, the square hub, keeps a flat roof.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** In room_2 and room_6, is the roof smooth, with no blocks, steps or upright edges?
- [ ] **[SHOULD]** Does each roof slope from a low side up to a high part, like Chardok?
- [ ] **[SHOULD]** Does the low part still feel roomy enough for a sarnak?

#### 429.4 A sarnak great hall (seed 3, room_6)

This tests a big stone hall. Its walls are masonry, and its roof is very tall. Go to **room_6**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1&focus=room_6)

- [ ] **[MUST]** Is the roof smooth, with no blocks or steps?
- [ ] **[SHOULD]** Does a sloping roof look right over these stone walls, or should a masonry hall's roof stay flatter?

#### Known, not this step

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

### Step 428: Doorway frames

[Step 428](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-428-Req-1](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/requirements.md#s-428-req-1) and
[S-428-Req-2](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/requirements.md#s-428-req-2)
([P-5-336](../pillars/P-5-look-and-feel/OPEN.md#p-5-336)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/cards/03-look.md)).

#### What changed

A doorway framed in the room's own wall read as a lump of wall (step 414, room 1 to room 5). A
plain doorway should blend into the wall; only a real door gets a frame, in another material. Before, a
doorway could get posts and a beam made of the room's own wall, so it looked like a lump of
wall. Now:

- A doorway with no door has no posts and no beam. It is a plain hole, flush with the wall.
- A doorway the rules mark for a door (a vault's) keeps its posts and beam, and they are made of
  a doorway material that is never the wall's: timber in a mine; dressed stone trim in a tomb or
  a forge, in a colour that stands out from the wall.
- A locked door doesn't change the walls. Its doorway is plain, and the door hangs in it.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test. A locked door shows as a red marker over its corridor.

#### 428.1 The goblin doorway from room 1 to room 5 is plain (seed 59)

Go to **room_1**, then walk to the doorway that leads to **room_5**. This is the doorway you
looked at in step 414.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=59&generate=1&focus=room_1)

- [ ] **[MUST]** Is the doorway a plain hole in the wall, with no posts or beam standing in it?
- [ ] **[MUST]** Does it blend in with the wall around it?

#### 428.2 The kobold doorways from room 1 are plain (seed 59)

Go to **room_1** and walk toward **room_10**, through room_5. Look at each doorway on the way.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=kobold&layout=graph&verticality=moderate&room_count=12&seed=59&generate=1&focus=room_1)

- [ ] **[MUST]** Is each doorway on the way a plain hole, flush with its wall?
- [ ] **[SHOULD]** Do the doorways still read as ways out of the room?

#### 428.3 A locked goblin door hangs in a plain doorway (seed 59, 3 locks)

The same goblin zone with 3 locks. Go to **room_5** and find the doorway to **room_10**: its
corridor has a red lock marker. A lock is only a note for whoever finishes the zone, so it must
not change the walls: the doorway is a plain hole like the others, with no posts or beam. Do
the same at **room_8**'s doorway to **room_11**.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&locks=3&seed=59&generate=1&focus=room_5)

- [ ] **[MUST]** Is each locked doorway a plain hole in the wall, with no posts or beam?
- [ ] **[MUST]** Does the zone look the same as in test 428.1, apart from the lock markers?

#### 428.4 A vault's doorway gets a stone frame (giant lava forge, seed 4)

A vault is a room the rules mark for a real door. Go to **room_4**, the vault, and look at its
doorways to **room_2** and **room_6**. Each has grey dressed stone posts and a beam standing
just inside the corridor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=giant&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=4&generate=1&focus=room_4)

- [ ] **[MUST]** Does each frame read as a doorway built for a door, not as part of the wall?
- [ ] **[MUST]** Is the grey stone clearly a different material from the forge's walls?
- [ ] **[MUST]** Do the other doorways in this zone, away from the vault, look like plain holes in the wall?
- [ ] **[SHOULD]** Does dressed stone trim fit a vault's door?

#### Known, not this step

- The frame stands a few steps inside the corridor from the room, not in the room's wall itself.
  A frame there would stand inside the room's wall.
- Only a vault's doorway is framed, and only when its corridor is long, tall and wide enough
  for posts and a beam and isn't a stair or a bridge, so frames are rare.
- The frame's material is the same size pattern for every race. A giant's doorway frame has
  human-sized planks or stones.
- With the procedural texture mode (not the default) the frame takes the plain wall painter, not
  a picture of its own.

<details>
<summary>Reference</summary>

- The change: `transitions.draw_transition` keeps a frame only where `door` (an end room's table
  in [`rules/rooms/transitions.toml`](../../rules/rooms/transitions.toml) says `door = true`: a
  vault); any other frame the weights draw is none, or a seam where the look changes. Nothing
  there reads the Gates (task 5): task 1 framed a Gate's corridor at its door, so a lock changed
  the TER, against the settled call that gates never touch geometry. `transitions.doorway_material`
  takes the frame's material from [`rules/doors/themes.toml`](../../rules/doors/themes.toml)
  `[doorways]`, as `doorway_<pack picture>_wall` (`textures.library.DOORWAY_PREFIX`).
- Look zones (moderate, 12 rooms): goblin and kobold 59 corr_3 (room_1 to room_5) was a frame
  in the room's rock, now none; goblin 59 with 3 locks: corr_11 (room_5 to room_10) and corr_6
  (room_8 to room_11) are the Gates', plain, and the build's rooms and corridors match the build
  with no locks; giant lava forge 4: corr_3 (room_4 to room_2) and corr_5 (room_4 to room_6),
  the vault's, framed in `floor_stone_trimsheet`.
- Over seeds 1-160 (nine races at home theme and the twelve unraced themes) with no locks,
  frames 3511 to 101 (the vaults'), every one of master's in its room's wall picture and none
  after. A theme with no vault (every race's home, the default dungeon, the cave) frames
  nothing. The rest is in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-428-doorway-frames/archive.md).

</details>

### Step 427: Sunken aisle and bare dais rooms

[Step 427](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-427-Req-1](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-1) and
[S-427-Req-2](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-2)
([P-5-340](../pillars/P-5-look-and-feel/OPEN.md#p-5-340),
[P-5-352](../pillars/P-5-look-and-feel/OPEN.md#p-5-352)). Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/04-look.md)).

#### What changed

No room had a middle walkway lower than its sides, like a nave or a sunken street. Now a throne room, a
ritual chamber or a barracks may have a sunken aisle: the walkway from door to door stays on
the floor, and the floor on both sides of it is raised, wall to wall, with steps down into the
walkway all along each side. A door in a side wall keeps its own way down to the walkway, so
that side is cut in two there, like a cross passage in a church.

Also, a room drawn big for a dais now gets its dais. Before, more than a third of them ended
up big and empty.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

#### 427.1 A sarnak throne room with a sunken aisle (seed 1)

Go to **room_5**, the throne room. Come in by the east or west door. The walkway runs straight
across the room between those two doors. The floor along the north and the south walls is
raised, with steps down to the walkway. The north door's way cuts the north side in two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_5)

- [ ] **[MUST]** Does the middle walkway read as a sunken road through the room, lower than its sides?
- [ ] **[MUST]** Do both raised sides meet the walls cleanly, with no gap and nothing poking through?
- [ ] **[MUST]** Can you walk up the steps onto each raised side, and back down?
- [ ] **[SHOULD]** Does the cut in the north side, where the north door comes in, look like it belongs?
- [ ] **[SHOULD]** The two north pieces stand at different heights (the floor rises under one). Does that look all right?

#### 427.2 A sarnak barracks with sleeping floors on both sides (seed 6)

Go to **room_6**, a barracks. Its middle walkway runs east to west; the floor along both sides
is raised like long sleeping platforms.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=6&generate=1&focus=room_6)

- [ ] **[MUST]** Does the room read like a long hall with raised floor along both sides?
- [ ] **[SHOULD]** Does it still read as a barracks, even with no rows of pillars?

#### 427.3 An ogre throne room's aisle leads to the throne (seed 8)

Go to **room_4**, the throne room in the ogres' warren. Its walkway runs between the east and
west doors, with raised floor on the north and south sides and the throne standing on the
walkway's floor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&seed=8&generate=1&focus=room_4)

- [ ] **[MUST]** Does the walkway read as the way through the room, with the sides raised above it?
- [ ] **[SHOULD]** Does the throne on the walkway look like a fair place for it?

#### 427.4 Big rooms get their dais (goblin seed 3)

Walk the zone and look at the big, tall rooms. Each one that was made big for a dais should
have one now (a dais, a stage across one end, or a sunken aisle).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** Do the big, tall rooms each have a raised floor of some kind?
- [ ] **[SHOULD]** Do the rooms with a dais still read as the zone's important rooms, not too many of them?

#### Known, not this step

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

### Step 426: Dais rooms read important

[Step 426](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-426-Req-1](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/requirements.md#s-426-req-1) and
[S-426-Req-2](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/requirements.md#s-426-req-2)
([P-5-338](../pillars/P-5-look-and-feel/OPEN.md#p-5-338),
[P-5-339](../pillars/P-5-look-and-feel/OPEN.md#p-5-339)). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/03-look.md)).

#### What changed

A dais marks a room that matters, so a room with a dais should be a big, tall room.
Before, the dais was picked after the room's size, so a dais could land in a small, low room.
Now the dais is picked first, and a room that gets one is drawn big and tall for its race. The
great hall is still the biggest room.

A dais can now also be a stage: it fills one whole end of the room, from wall to wall, with its
steps running all the way across the front, like a stage in a playhouse.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

#### 426.1 A goblin storeroom with a dais is one of the big rooms (seed 3)

Go to **room_6**, a long storeroom with a dais near its north wall. Walk through a few of the
other rooms first, then come back. This room should feel like one of the zone's important rooms:
bigger and much taller than the plain rooms round it, with the dais standing out in it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&verticality=moderate&room_count=12&seed=3&generate=1&focus=room_6)

- [ ] **[MUST]** Does room_6 read as one of the bigger, taller rooms of the zone, not a side room?
- [ ] **[MUST]** Does the dais look like it belongs to an important room, and not squeezed in?
- [ ] **[SHOULD]** Does the great hall (room_4, the throne room) still feel like the biggest room?

#### 426.2 A sarnak throne room's stage runs wall to wall (seed 1)

Go to **room_5**, the throne room and great hall. Its south end is a stage: a raised floor from
the west wall to the east wall, with its steps running the whole way across the front, and the
throne on it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_5)

- [ ] **[MUST]** Does the south end read like a stage in a playhouse, facing the room?
- [ ] **[MUST]** Does the stage meet both side walls cleanly, with no gap and nothing poking through?
- [ ] **[MUST]** Do the steps across its front look like one wide flight, not a narrow stair?
- [ ] **[SHOULD]** Does the throne on the stage look like the room's focus from the doors?

#### Known, not this step

- In a temple or a tomb (the lizardman's and the froglok's homes) most rooms are a shrine or a
  ritual chamber, and each of those always has a dais, so there the dais rooms are many and not
  all of them stand out.
- A stage needs a straight end of floor with no door in it or beside it; a round or wandering
  room, or a great hall with doors on every side, keeps an ordinary dais.

<details>
<summary>Reference</summary>

- The change: `layout_engine.GraphEngine._dais_rooms` draws each room a dais room before its
  size, on a stream seeded from the room stream's state, at `room_layouts.dais_odds` (the mean
  over the recipes its kind may take of each one's likeliest dais line) times the Features
  control's chance scale; `topology.embed.dais_size` draws a dais
  room at the large class's footprint (or its own, if bigger) and the huge class's height;
  `room_layouts.place` then takes a dais line in a dais room at its chance over those odds,
  and in no other room. A stage is `room_layouts._stage` (a recipe line's `stage` odds), its
  steps across its front `geometry.step_plans(..., across=spans_walls(...))`.
- Look zones (moderate, 12 rooms): goblin 3 room_6, a storeroom, 140.5 x 56.2 u and 30.6 u
  tall, 1.67 times the zone's median room's floor and 1.56 times its height, a 5.1 u dais with
  its steps on its east side (on master the same room stood 15.3 u tall, 0.89 of the median,
  with no dais); sarnak 1 room_5, the
  throne room, a stage 200 u across and 48 u deep, 11.4 u high, five steps on its north front.
- The numbers over seeds 1-160, per race, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/archive.md).

</details>

### Step 406: Door width and ceiling

[Step 406](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-406-Req-1](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/requirements.md#s-406-req-1)
and [S-406-Req-2](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/requirements.md#s-406-req-2).
It is the third build step of the race build profile
([P-5-274](../pillars/P-5-look-and-feel/OPEN.md#p-5-274); step 394's
[profile values](../pillars/P-5-look-and-feel/slices/S-394-race-homes/design.md#profile-values-step-395)),
after [step 401](#step-401-size-mix-and-door-places)'s size mix and door places. Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/cards/04-look.md)).

#### What changed

In the old race homes the doors are not all one size. Goblins, ogres and trolls dig doorways as
wide as a hall and a half; lizardmen and humans keep them narrow. Ours were all one width, the
width of the hall behind them. Now a race's doorway is its own width where it meets the room,
and the hall behind it stays the usual width: the hall's walls slant out to meet the wider
doorway, like a dug mouth ([step 392](../pillars/P-5-look-and-feel/slices/S-392-dug-mouths/tasks.md)). This happens on plain halls only:
stairs, framed doors, breaches and the entry keep their doors as before.

Roofs change by race too. Goblins, kobolds and lizardmen keep flat roofs. Gnolls, frogloks and
sarnaks get uneven roofs that rise and fall across the room. Ogres, trolls and giants get domed
roofs in about half their rooms: higher over the middle of the room, lower by the walls.

A dungeon with no race is built as before.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

#### 406.1 An ogre warren's domes and doors (seed 1)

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

#### 406.3 A gnoll warren's uneven roofs (seed 1)

Walk the gnoll warren. Look up in **room_2** and **room_5** (the throne room).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=gnoll&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** Does the roof rise and fall across each room, not lie flat?
- [ ] **[MUST]** Is there still headroom everywhere you can walk?
- [ ] **[SHOULD]** Do the stalactites still hang from the roof, none reaching the floor?

#### Known, not this step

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

### Step 404: Hewn raised floor

[Step 404](../pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-404-Req-1](../pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/requirements.md#s-404-req-1).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-404-hewn-raised-floor/cards/03-look.md)).

#### What changed

In stock hewn dungeons like Kaesora, Guk and Sebilis, part of the floor in many rooms rises up: a
broad stretch along a wall that climbs gently above the rest of the room. Our hewn rooms had
that bump too, but it was so low that it hardly showed. Now a hewn room's floor can rise
higher, about as high as a body is tall at the most, so a player sees a raised part and walks
up onto it. Rough and built rooms don't change.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

#### 404.1 A hewn room with a raised side (seed 9)

Go to **room_0**, the hewn room you start in. Part of its floor, along a wall away from the
doors, rises above the middle of the room. **room_4** (a hewn hub shaped like a cross) and
**room_11** (a hewn room with a block in it) have one too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=flat&room_count=12&finish=5&seed=9&generate=1&focus=room_0)

- [ ] **[MUST]** Does part of room_0's floor rise up above the middle of the room, so you can see
      it is higher?
- [ ] **[MUST]** Can you walk up onto the raised part and back down again without getting stuck
      or sliding?
- [ ] **[MUST]** Is the floor flat where you stand at the start and in each doorway?
- [ ] **[SHOULD]** Does the raised part climb gently, like worn rock, and not as a sharp step?
- [ ] **[SHOULD]** Do room_4 and room_11 have a raised part too?

#### Known, not this step

- A dais in a hewn room is still small: it covers less of the room than a stock one, so the
  room survey doesn't count it as raised floor on its own. The rising floor carries the count.

<details>
<summary>Reference</summary>

The change: `rules/walls/hewn.toml` `floor_relief_h` from `[0.0, 0.5]` to `[0.0, 0.8]` (a hewn
floor rises up to 0.8 H, 4.8 u for a human, the top of stock's 4.9 u floor relief band).
`add_relief` keeps the floor flat in the room's Core and every Throat and climbs no edge over
`MAX_GRADE` (0.45), so the raised part is a gentle rise the walk agent climbs.

The link was built the way the server builds it (`ZonePlan.from_controls`, then
`generate_validated` at the pinned seed): it validates first try. With `finish=5` each room draws
its own finish near 5, so most rooms are hewn and room_5 is rough.

Raised rooms at seed 9 (room survey: floor over 2 u above the room's median, on at least 0.08
of it):

| Room | Before (share, rise) | After (share, rise, highest) |
|---|---|---|
| room_0 entrance | 0.11, 2.6 u | 0.17, 3.8 u, 4.9 u |
| room_6 chamber, dais | 0.19, 4.0 u | 0.22, 4.3 u, 6.5 u |
| room_4 hub (cross) | - | 0.10, 2.6 u |
| room_11 chamber, plinth | - | 0.09, 2.5 u |

The zone's raised share went from 0.17 to 0.33 (stock hewn: 0.15 to 0.65).

</details>

### Step 401: Size mix and door places

[Step 401](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-401-Req-1](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/requirements.md#s-401-req-1)
and [S-401-Req-2](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/requirements.md#s-401-req-2).
It is the second build step of the race build profile
([P-5-274](../pillars/P-5-look-and-feel/OPEN.md#p-5-274); step 394's
[profile values](../pillars/P-5-look-and-feel/slices/S-394-race-homes/design.md#profile-values-step-395)),
after [step 397](../pillars/P-5-look-and-feel/slices/S-397-race-height-finish/tasks.md)'s heights. Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/cards/03-look.md)).

#### What changed

In the old race homes a few rooms are huge and most are small: Oggok has one great cavern
fifteen times the size of its usual room. Ours had rooms of about the same size everywhere. Now
a race's biggest rooms are great halls as big as a room may be, and its other rooms are smaller,
so the halls stand out. Ogres, trolls, lizardmen, goblins and frogloks get the smallest
everyday rooms; gnolls, kobolds, sarnaks and giants keep roomier ones.

Doors used to sit in the middle of their wall almost every time. Now a race's doors sit off
the middle as often as its old homes' do: goblins, gnolls, kobolds, frogloks and giants mostly
off the middle, ogres, trolls and lizardmen more often in it. A door still keeps a piece of wall
to the corner ([step 391](../pillars/P-7-engaging/slices/S-391-door-places/tasks.md)), and its hall still runs straight.

A dungeon with no race is built as before.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in
each test.

#### 401.1 An ogre warren's great halls (seed 1)

Walk the ogre warren. Its great hall, the throne room **room_5**, and its two next biggest rooms,
the warrens **room_2** and **room_6**, should feel far bigger than the rest: most of its rooms are
small.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_5)

- [ ] **[MUST]** Does room_5 stand out as a great hall, and room_2 and room_6 as big halls, much
  bigger than the others?
- [ ] **[MUST]** Are most of the other rooms small, without any feeling too tight for an ogre?
- [ ] **[MUST]** Can you walk every room and every hall, up and down every ramp and stair?
- [ ] **[SHOULD]** Do the halls between rooms still look a sensible length next to the big rooms?

#### Known, not this step

- Stock's great halls are bigger than a room may be here: Oggok's is 50 bodies across, ours stop
  at 26 (the room band). Built floors are also laid in whole tiles, which rounds a small race's
  smallest rooms up. So our size mix sits near 3 to 5 where stock's runs 4 to 19.
- A giant's doors read off the middle about 1 in 4 of the time, not stock's 1 in 6: the reading
  counts openings that are no door of ours.
- Humans keep their doors in the middle: a dungeon with no race is not always built by humans
  (as for the walls in [step 397](../pillars/P-5-look-and-feel/slices/S-397-race-height-finish/tasks.md)).

<details>
<summary>Reference</summary>

- The change: `SIZE_MIX`, `SIZE_MIX_DEPTH`, `class_side`, `class_spread`, `DOOR_CENTRED` and
  `DOOR_MIDDLE` in [`generators/semantics.py`](../../generators/semantics.py); the size draw in
  [`generators/topology/embed.py`](../../generators/topology/embed.py) `room_size`; the door
  draw in [`generators/layout.py`](../../generators/layout.py) `_race_door_across`
  (`DOOR_OFF_MIDDLE`, 0.25 of the wall's half; `corner_margin` and half a corridor from each
  end; one place for both ends, read off a hash of the two rooms' ids and footprints). The
  layout engine's size draw ([`generators/layout.py`](../../generators/layout.py)) is unchanged:
  the mix is the graph layout's, the default.
- Seed 1 at step 401: the ogre warren's room_3 and room_8 were 21 x 25 H, its other rooms 8.5 to
  17 H a side, 16 of its 25 doors in their wall's middle; the goblin warren's room_3 and room_8
  were 23 H square, its others 9 to 23 H, 6 of its 25 doors in the middle.
- Seed 1 as built now (2026-12-14), box and floor (outline) area, H the race's height (ogre 9 u,
  goblin 6 u). Ogre: room_5 (throne, huge) 26 x 25.4 H, 41,700 u²; room_6 and room_2 (warrens,
  huge) 16.9 x 25.4 H, 27,900 and 25,700 u²; then room_3 18,600 and room_9 17,700 u²; the other
  seven rooms 8.4 to 16.9 H a side, 4,900 to 12,000 u² (room_8 is now one of the smallest,
  76 u square). Goblin: room_5 26 x 25.8 H, 19,200 u²; room_6 and room_2 18.7 x 23.3 H, 12,700
  and 12,100 u²; the others 2,600 to 8,900 u². Door places not measured again.
- A raced zone's huge room is drawn at the footprint band's top (26 H long, the short side 26 H
  over the root of its drawn aspect); the classes under it run from the band's floor (8 H) so a
  medium room is the race's mix under the hall in area, no deeper than 9.2 H; they draw with no
  upward tail. The class sides in H, tiny to huge: giant 8.0, 9.7, 12.8, 17.9, 26; gnoll and
  kobold 8.0, 9.3, 12.3, 17.3, 26; sarnak 8.0, 9.0, 11.6, 16.6, 26; froglok 8.0, 8.2, 9.4,
  13.3, 26; goblin, troll, ogre and lizardman 8.0, 8.1, 9.3, 13.2, 26.
- The measures are step 394's, on the built mesh, over seeds 1-20, moderate, 12 rooms, each
  race's home theme: the task 1 commit holds the before and after tables against stock.

</details>

## Surfaces and light

Textures, materials, liquids and light.

### Step 435: Wall texture strip

[Step 435](../pillars/P-5-look-and-feel/slices/S-435-wall-strip/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-435-Req-1](../pillars/P-5-look-and-feel/slices/S-435-wall-strip/requirements.md#s-435-req-1). It
comes from [step 393](../pillars/P-7-engaging/slices/S-393-hall-lengths/tasks.md)'s look: in seed 2009 a strip of wall
texture was out of line with the faces beside it ([P-5-376](../pillars/P-5-look-and-feel/OPEN.md#p-5-376)).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-435-wall-strip/cards/03-look.md)).

#### What changed

A hall is built in short pieces. On one side of every rough hall, each piece started its
bricks in the wrong place, so the wall broke into narrow strips, floor to roof, each one
shifted from the next. The big halls next to room_1 had this. Now every piece carries on from
the one before it, and a straight hall's bricks line up with the rooms' walls.

The same fix went into a few other walls built in pieces: pillars and other solid shapes in
a room, winding tunnels, the round walls of a spiral stair and of a pit ramp, and the one spot
where a room's wall texture closed its loop (now always in a corner).

A test checks every wall in 40 zones for this.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

#### 435.1 The halls by room_1 (seed 2009)

Go to **room_1**. Walk into the big halls on its east and west sides and look along each wall.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Do the brick walls read even, with no narrow strip of bricks that sits off from the bricks beside it?

#### 435.2 A spiral stair (seed 2009)

Go to the spiral stair in the hall **corr_2** (from room_5 up to room_9). Walk up it and look at
its round walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=corr_2)

- [ ] **[MUST]** Does the rock on the stair's walls run on round the curve, with no strips?

#### 435.3 A pit ramp (seed 2009)

The link opens on a pit ramp, a hall that winds down round a pit (by room_8, a goblin part).
Walk down the ramp and look at the wall beside you and the ledge's edge.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=22,-68,-120)

- [ ] **[MUST]** Does the rock on the pit's walls run on round the curve, with no strips?

<details>
<summary>Reference</summary>

- The cause: `_add_rough_leg` in [`generators/geometry.py`](../../generators/geometry.py) laid
  one wall's pieces from each piece's far end back while counting its texture run forward,
  so each piece's `u` started a piece and a half off its neighbour's (0.48 of a repeat at
  15 u pieces). `_add_winding_leg` and `_add_solid` did the same.
- The fix: each wall piece carries the run on from the one before, and a hall's walls start
  world-aligned; a rough leg counts each side from both ends toward its sharpest bend, so its
  ends meet the room walls in step. Curved walls (spiral stair, pit ramp) take `u` from the
  distance along them, not each facet's own projection; an Outline room's wall loop closes
  its run at its sharpest corner; a broken opening's rim is laid flat triangle by triangle,
  each at true scale.
- Measure (`tests/test_wall_texel.py`, seeds 1-40 over ten races and themes, 400 builds):
  wall faces off their material's scale by more than 5%, and broken seams between two
  coplanar faces of one wall. Before: 88 off-scale faces, 12794 seams, 36 seeds with any.
  After: 0, 0, 0.

</details>

### Step 431: Material test zone

[Step 431](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It builds
[S-431-Req-1](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/requirements.md#s-431-req-1) and
[S-431-Req-2](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/requirements.md#s-431-req-2).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/cards/03-look.md)).

#### What changed

Before, a wall, floor or ceiling texture only showed up when some seed and theme happened to use it, so judging a
new texture meant hunting for a build. Now one test zone shows them all: a room for every texture set the rules
hold, its faded "abandoned" and "ruined" versions, and a room for each doorway frame. Each room is named, and all
the rooms are joined in one walk. A texture added to the rules shows up in the zone by itself.

#### How to test

The tests below use the web page ([How to run a test](README.md#how-to-run-a-test)) and, if you like, the RoF2
test client. The page does not build this zone: run the script first.

1. **Make the zone.** In the repo, run `python scripts/material_test_zone.py`. It takes under a minute and prints
   where it wrote the zone. `--theme temple` makes just one theme's rooms; `--material wall_rock` just the rooms
   that show one picture.
2. **On the page**, open the gallery link in each test. Each tile is one material, cut from the zone and shown
   face on, evenly lit, at its real size: a piece of wall two players tall, a square of floor or ceiling, or a
   doorway frame. The orange bar beside it is one player tall. Its label is the material's name, the picture it
   draws, and the room it is in.
3. **The whole zone** is the file `output\gallery\material_test\zone.glb` (click any tile's label to download it).
   Open it in any 3D viewer, such as Windows' 3D Viewer. Each room is named on the in-game map too.
4. **In the client** (optional): the files are in `output\material_test\material_test\v1\export\arena\`. Follow
   its `INSTALL.txt`, which ends with every room and the `#goto` that puts you in its middle. Work only in the test
   client, `F:\emu\rof2_client`, never in `F:\everquest_rof2`. Press **M** in game to see each room's name.

#### 431.1 Every material is easy to judge

**What it's for:** you can look at each texture on its own, side by side with the others, and tell what it is
meant to be.

- [Link to test](http://localhost:5180/?gallery=material_test)

Checks:

- [ ] **[MUST]** Can you read each tile's name and tell which room is which?
- [ ] **[MUST]** Does each texture look like what its name says (dirt reads as dirt, brick as brick, ice as ice)?
- [ ] **[SHOULD]** Do the "abandoned" and "ruined" rooms look faded and worn next to the room they come from?
- [ ] **[SHOULD]** Do the three doorway rooms show a frame that stands out from the wall around it?

#### 431.2 At a real scale

**What it's for:** each room is a normal human-sized room, so a brick or a floor tile should look as big as it
would in a real zone.

- [Link to test](http://localhost:5180/?gallery=material_test), then walk the rooms in the client or `zone.glb`

Checks:

- [ ] **[MUST]** Do the bricks, tiles and planks look the right size next to a player?
- [ ] **[SHOULD]** Does any texture repeat so much that you can see it tile across the wall or floor?

#### 431.3 Nothing reads wrong

**What it's for:** a last look for anything odd: a texture too dark or too bright, stretched, blurry, or the
wrong colour for its theme.

- [Link to test](http://localhost:5180/?gallery=material_test)

Checks:

- [ ] **[MUST]** Is every texture free of stretching or blur?
- [ ] **[SHOULD]** Is each texture's colour right for its theme (an ice keep pale and cold, a lava forge dark and
      sooty)?
- [ ] **[SHOULD]** Tell the lead any room whose texture you would change, by its name.

#### Known, not this step

- Wilderness ground (grass, dirt, mud and the rest on the open land) is not in this zone: it is drawn on hills, not
  in rooms. Step 424's liquids will join this zone later
  ([S-431-Req-3](../pillars/P-5-look-and-feel/slices/S-431-material-test-zone/requirements.md#s-431-req-3)).
- The city's ceiling is its open sky, so its room has a sky for a roof.

<details>
<summary>Reference</summary>

- Script: [`scripts/material_test_zone.py`](../../scripts/material_test_zone.py); plan:
  [`generators/material_zone.py`](../../generators/material_zone.py); tests:
  [`tests/test_material_test_zone.py`](../../tests/test_material_test_zone.py).
- 46 rooms, 93 materials: 19 texture sets, 24 District variants (12 Purposes, abandoned and ruined), 3 doorway
  frames. Rooms 80 x 80 u, ceiling 40 u, corridors 18 u wide and 24 u high, all floors at 0, in a snake of 7
  columns. Built at seed 431 with the default texture rules (no API key); `--textures procedural` draws every
  surface from its recipe painter instead.
- The gallery is written to `output/gallery/<name>/` in the checkout the script runs in; the page at
  `localhost:5180` reads the lead's checkout, so run the script there.

</details>

### Step 419: Painted lava

[Step 419](../pillars/P-5-look-and-feel/slices/S-419-painted-lava/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). Another session owns the
liquids work (steps 419 and 421); this look is its task 2
([card](../pillars/P-5-look-and-feel/slices/S-419-painted-lava/cards/02-look.md)).

#### What changed

Lava is a painted picture now, drawn at the same pixel size as the ground around it, not a
flat glowing colour. The zone still lights it with its glow.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test).

#### 419.1 A lava forge's lava

Walk to the lava (the link starts you at one lava pool, `lava_6`). Look at it up close and from
across the room.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=lava_forge&layout=graph&verticality=moderate&room_count=12&seed=2&generate=1&focus=lava_6)

- [ ] **[MUST]** Does the lava read as lava, its pixels the same size as the floor's beside it?
- [ ] **[SHOULD]** Is the glow right beside it, not so strong that the picture washes out?

#### 419.2 A wilderness's lava patch

A small wilderness with the Element set to lava lays a lava patch. The link has no seed, so
each build is new: find the patch from the Map.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&elemental_tint=lava&generate=1)

- [ ] **[MUST]** Does the patch read as lava against the grass and rock round it?
- [ ] **[SHOULD]** If you take it into the game, does it read the same there?

### Step 62: District looks

[Step 62](../pillars/P-7-engaging/slices/S-62-district-looks/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on your look
([task 5](../pillars/P-7-engaging/slices/S-62-district-looks/cards/05-look.md)).

#### What changed

Each kind of area (a District's Purpose) now has its own light colour: a tomb glows a pale grave green, a sunken ruin
sea teal, a fortress torch amber, a cave blue-grey. Before, most areas were lit the same torch orange, and a tomb next to
a sunken ruin was the same cool blue on both sides ([P-7-11](../pillars/P-7-engaging/OPEN.md#p-7-11)). An abandoned or
ruined area now loses colour toward grey instead of turning blue. Each area also gets its own boss room: a cave area's
boss is always its crystal grotto, and a crystal grotto never sits off to the side as a dead end
([P-7-13](../pillars/P-7-engaging/OPEN.md#p-7-13)).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** to see where each District is.

#### 62.1 A tomb next to a sunken ruin

A tomb (where you come in) joined to a sunken ruin. Before this step, the two rooms on either side of the hall between
them were both lit the same cool blue. Walk from the way in to the sunken ruin: on the map it's the second District,
and the hall into it starts at room_1.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&verticality=moderate&districts=1&district_plan=tomb,sunken_ruin&seed=4&generate=1)

- [ ] **[MUST]** When you cross from room_1 into room_3, does the light change colour (green in the tomb, blue-green
      in the sunken ruin)?
- [ ] **[MUST]** Does each District keep one light colour through its rooms, so you can tell which one you're in by
      the light alone?
- [ ] **[SHOULD]** Does the tomb's green read as a tomb (ghostly, cold), not as something cheerful?
- [ ] **[SHOULD]** Are both Districts light enough to walk through? (They are a little darker than before.)

#### Known, not this step

- Sparse cave Districts: some cave rooms have no decor ([step 22 archive](../pillars/P-7-engaging/slices/S-22-district-looks/archive.md)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| The lights | [`rules/lights/districts.toml`](../../rules/lights/districts.toml): one hue, saturation and value per Purpose. A District room takes its Purpose's hue and saturation at its Room_Type's level times the Purpose's value |
| Alike | [`generators/semantics.py`](../../generators/semantics.py) `lights_alike`: under 30° of hue apart AND under ×1.4 in level; a light under 0.15 saturation is judged by level only |
| Conditions | `_district_light`: abandoned and ruined lose 25% and 45% of their colour toward grey at the same hue (before: toward cold blue), then ×0.65 and ×0.45 |
| Thresholds | `separate_threshold_lights`: an alike child end is dimmed just past ×1.4; the layout runs it again on its final Thresholds |
| Boss rooms | `_label_districted`: the climax role takes the Purpose's climax type before the room's kind; a `deep` room that isn't a climax takes the arc at its depth |
| Seeds 1–40 (and 1840275513), graph and classic, 490 Thresholds | ends alike 72 → 0; Districts alike 41 → 0; cave Districts whose boss isn't a crystal grotto 95 of 246 → 0; crystal grottos that aren't a boss 37 → 0 |
| 62.1 through `/api/generate` (seed 4) | before (master `709e5fd`): `corr_8` room_1 ossuary and room_3 ossuary both hue 218, level 0.44 and 0.42. After: hue 145 (level 0.31) and hue 180 (level 0.29). Tomb mean hue 145, sunken ruin 180. Sunken ruin's boss room_11 was a ritual chamber, now an inner sanctum |
| 62.2 through `/api/generate` (seed 1840275513) | before: fortress boss room_8 armory, cave boss room_11 collapsed gallery, room_5 crystal grotto as a dead end. After: throne, crystal grotto, no other grotto. The cave is `cave_abandoned` (mean level 0.21) |

</details>

### Step 54: District purposes

[Step 54](../pillars/P-7-engaging/slices/S-54-district-purpose/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on your look
([task 4](../pillars/P-7-engaging/slices/S-54-district-purpose/cards/04-look.md)).

#### What changed

Each area of a dungeon (a District) now gets a drawn state: as built, abandoned, or ruined. Before, a dungeon of one
kind of area just flipped back and forth (as built, abandoned, as built), and ruined never showed up
([P-7-12](../pillars/P-7-engaging/OPEN.md#p-7-12)). An abandoned area is greyer and dimmer than an as-built one; a
ruined area is greyer and darker still. Only the colours and the light change: the rooms and halls are the same. The
zone's sidecar file also now says the right District for every room in its layout list
([P-7-14](../pillars/P-7-engaging/OPEN.md#p-7-14)).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** to see where each District is.

#### 54.1 A temple in three states

A temple dungeon in three Districts, all of them temple. District 0, where you come in, is as built. District 1 is
ruined, and District 2 is abandoned. Walk from the way in to each of the other two.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_plan=temple,temple,temple&seed=3&generate=1)

- [ ] **[MUST]** Do the three Districts look different from each other as you cross from one to the next?
- [ ] **[MUST]** Is the ruined District the greyest and darkest of the three?
- [ ] **[MUST]** Does the abandoned District sit between the other two: greyer and dimmer than where you came in, but
      not as dark as the ruined one?
- [ ] **[SHOULD]** Does the ruined District still look like a temple, only worn down, not like some other kind of
      place?
- [ ] **[SHOULD]** Is the ruined District light enough to walk through without getting lost?

#### Known, not this step

- A second cave District gets no crystal grotto boss ([P-7-13](../pillars/P-7-engaging/OPEN.md#p-7-13)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| The draw | [`generators/districts.py`](../../generators/districts.py) `draw_conditions`: weights as built 3 : abandoned 2 : ruined 1 for every District past District 0; a District with its parent's Purpose drops its parent's level; `abandoned_vs_active` drops as built. It uses a generator salted off the layout's (`condition_rng`), so nothing else in the build moves |
| Seeds 1–40, 16 rooms, before → after | sequential: as built 116 → 78, abandoned 0 → 24, ruined 0 → 14; three temples: 64 / 52 / 0 → 56 / 35 / 25 |
| Looks per level | [`generators/semantics.py`](../../generators/semantics.py) `VARIANTS`: saturation 1 / 0.5 / 0.25, value 1 / 0.85 / 0.7, light 1 / 0.65 / 0.45, light mood `lit` / `dim` / `faint` |
| 54.1's zone | through `/api/generate` (seed 3): District 0 `temple` lit, District 1 `temple_ruined` faint, District 2 `temple_abandoned` dim; `layout.rooms` Districts 0, 1, 2, none differing from `rooms[*].district` |

</details>

## Decor and Sites

What stands in a room or on the land. Decor comes last.

### Step 53: Wilderness sites

[Step 53](../pillars/P-7-engaging/slices/S-53-sites/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). Waiting on your look
([task 5](../pillars/P-7-engaging/slices/S-53-sites/cards/05-look.md)).

#### What changed

A farm in the wilderness often had no barn: the house was put down first, in a random spot, and took the only ground
the big barn fit on ([P-7-32](../pillars/P-7-engaging/OPEN.md#p-7-32)). Now the barn goes down first, and the house and
barn stand close to the fenced pen, the way farms do in the Karanas. The altar stone, a flat stone on two
uprights, was built but never used ([P-7-33](../pillars/P-7-engaging/OPEN.md#p-7-33)). Now some shrines have one in the
middle in place of the tall monument, like the lone dolmens of the Feerrott. And Dense never has fewer of any kind of
place than Normal ([P-7-31](../pillars/P-7-engaging/OPEN.md#p-7-31)).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). The Sites are the buildings and stones out in the open. Click
**Map** to find them: the filled points on the map are where Sites stand.

#### 53.1 A farm with its barn

A small wilderness with one farm in the north-east: a house, a big barn and a fenced pen.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=6&generate=1)

- [ ] **[MUST]** Does the farm have a house, a big barn and a fenced pen?
- [ ] **[MUST]** Do the house and the barn stand near the pen, so the farm looks like one place, not two?
- [ ] **[MUST]** Can you walk into the house?
- [ ] **[MUST]** Can you walk all the way round the barn and into the pen's open side?
- [ ] **[SHOULD]** Is there a clear way into the farm from the open ground, not blocked by the barn?

#### 53.2 An altar stone

The same zone has a shrine in the north-west: a ring of standing stones with an altar stone in the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=6&generate=1)

- [ ] **[MUST]** Is there a flat stone on two upright stones in the middle of the ring?
- [ ] **[MUST]** Does the altar stone sit on the ground, not floating or sunk out of sight?
- [ ] **[MUST]** Can you walk up to the altar stone between the standing stones?
- [ ] **[SHOULD]** Does it look like an old shrine you would find in the wilds?

#### Known, not this step

- Farms are rarer here than in stock plains zones, and ruins more common
  ([P-7-29](../pillars/P-7-engaging/OPEN.md#p-7-29)).
- An outdoor dungeon's hill points mostly fit only small places, so farms are rare there
  ([P-7-30](../pillars/P-7-engaging/OPEN.md#p-7-30)).

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| Seed 6, small, Normal | 2550 x 3900 u; 6 Sites: a farmstead at (1066, 908) (hut, barn, a pen of four fences), a shrine at (-643, 916) (an altar stone ringed by five standing stones), a ruin, a camp and two huts |
| Seed 6, small, Dense | 8 Sites: Normal's first five; a second farmstead at (377, 38) (hut, barn, three fences); at (1173, 1470) a camp where Normal has a hut; a hut at (-153, 1383); POIs by purpose at Dense: interior 5, gathering 4, Light_Spot 2, altar 1, treasure 1 (Normal: 4, 2, 1, 1, 1) |
| Placement | [`generators/sites/placement.py`](../../generators/sites/placement.py): lines of one rank go biggest Structure first; a cluster line draws `CLUSTER_TRIES` (120) spots and takes the fitting one nearest a Structure already standing |
| Recipe | [`rules/sites/sites.toml`](../../rules/sites/sites.toml): the shrine's monument line has `instead = { altar_stone = 0.15 }` (9 of 55 stock lone stone Sites are dolmens) |
| Barns, seeds 1-100 at Normal, human | 15 of 28 farmsteads before, 28 of 28 after |
| The survey's read-back, seeds 1000-1079 at Normal | farmsteads split in two by [`scripts/site_survey.py`](../../scripts/site_survey.py)'s 100 u linkage: 74 before, 0 after |
| Checked | through the plan path the page uses (`plan_to_spec`, `sites_for`); both zones built and passed the walk gate on the first build; not looked at in 3D |

</details>

## The page and the map

The browser page's own tools.

### Step 417: Rule editor

[Step 417](../pillars/P-1-web-app/slices/S-417-rule-editor/tasks.md) is part of
[P-1, Web app and controls](../pillars/P-1-web-app/PLAN.md), for
[S-417-Req-1](../pillars/P-1-web-app/slices/S-417-rule-editor/requirements.md#s-417-req-1).
Waiting on your look ([task 4](../pillars/P-1-web-app/slices/S-417-rule-editor/cards/04-look.md)).

#### What changed

The recipes and rules that shape a build live in files under `rules/`. Until now you changed
them by hand and found out a word was wrong only when a build failed. A new page, the **Rule
editor**, opens those files. The room recipes and the room Scales show as forms: every list
you pick from is the same list the build checks, so you can't pick a word the build refuses.
Each change is checked by the build's own check as you make it, and **Save** works only when
the file passes. Every other rule file opens as text, checked the same way.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test), but open the Rule editor instead of
the main page for steps 1 and 2. A save changes the rule file on the build machine, so the
last test puts the recipe back the way it was.

#### 417.1 The room recipes open as a form

Open the room recipes. The page lists every rule file on the left; `rooms/layouts.toml` is
open, marked "form". Open **By room type** and find **storeroom**.

- Open <http://localhost:5180/rules.html?file=rooms/layouts.toml>

- [ ] **[MUST]** Does the status line say the loader takes it, with no changes?
- [ ] **[MUST]** Does storeroom's first line read dais, far_end, share 0.2, chance 0.3?
- [ ] **[MUST]** In that line's **kind** list, are the only choices pillar, plinth, boulder, dais, sunken and pit?
- [ ] **[SHOULD]** Does **Text** show the file with all its comments, and **Form** bring the form back?

#### 417.2 A bad number shows the build's own message

Still on storeroom's dais line, type **1.5** in **chance**. A chance can't be more than 1, so
the status line turns red with the build's message, and Save greys out. Then put **0.3** back.

- Open <http://localhost:5180/rules.html?file=rooms/layouts.toml>

- [ ] **[MUST]** With 1.5, does a red line say `types.storeroom › features[0].chance: found 1.5, expected a number from 0.0 to 1.0`?
- [ ] **[MUST]** Is **Save** greyed out while it's red?
- [ ] **[MUST]** With 0.3 back, does the status say "No changes" again?

#### 417.3 Change the storeroom dais and build with it

Set storeroom's dais **chance** to **1** and **share** to **0.4**, and click **Save**. Then
use the box on the right: race goblin, rooms 12, seed 3, and **Build in the viewer** (the link
below is the same build). On the Map, the rooms labelled storeroom (about five of them) should
each have a big raised dais at the far end, about two fifths of the floor.

- Open <http://localhost:5180/rules.html?file=rooms/layouts.toml>, then
- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** Does Save say "Saved rooms/layouts.toml"?
- [ ] **[MUST]** Does every storeroom on the Map have a dais at its far end?
- [ ] **[SHOULD]** Is each of those daises big, close to half the room's floor?
- [ ] **[MUST]** Back in the editor, set chance back to 0.3 and share back to 0.2, and Save. Does the status say the loader takes it?

#### Known, not this step

- Only the room recipes and the room Scales have forms. The other rule files (transitions,
  wall styles, shapes, topology, decor and sites) open as text, still checked by their own
  loader; their forms are the slice's follow-ups in its
  [archive](../pillars/P-1-web-app/slices/S-417-rule-editor/archive.md).
- The door themes (`rules/doors/themes.toml`) and District lights (`rules/lights/districts.toml`)
  aren't listed: nothing checks them on load yet.

<details>
<summary>Reference</summary>

- Page: [`web/rules.html`](../../web/rules.html), [`web/src/rules.ts`](../../web/src/rules.ts).
  Routes in [`server/app.py`](../../server/app.py): `GET /api/rules`, `GET /api/rules/file/<path>`,
  `POST /api/rules/check`, `POST /api/rules/save`; the schemas, checks and in-place writes in
  [`generators/rule_schema.py`](../../generators/rule_schema.py).
- A form save writes only the values that changed, in place; a save with no change writes the
  same bytes ([`tests/test_rule_schema.py`](../../tests/test_rule_schema.py)).
- Seed 3 goblin, 12 rooms, `graph` layout: the planned rooms put storerooms at room_5, room_6,
  room_8, room_10 and room_11 (from `plan_to_spec`; a build that rerolls its rooms seed may
  place them differently, so the checks name the Map's labels, not ids).

</details>

### Step 378: District fill

[Step 378](../pillars/P-4-true-layout/slices/S-378-district-fill/tasks.md) is part of
[P-4, True layout](../pillars/P-4-true-layout/PLAN.md), for
[S-378-Req-1](../pillars/P-4-true-layout/slices/S-378-district-fill/requirements.md#s-378-req-1),
[S-378-Req-2](../pillars/P-4-true-layout/slices/S-378-district-fill/requirements.md#s-378-req-2) and
[P-4-17](../pillars/P-4-true-layout/OPEN.md#p-4-17).
Waiting on your look ([task 3](../pillars/P-4-true-layout/slices/S-378-district-fill/cards/03-look.md)).

#### What changed

On a map with Districts the role colours said again what the words already say (hub, climax,
dead end), and hid which District a room is in ([step 78](../pillars/P-4-true-layout/slices/S-78-district-map/archive.md)'s look). So the rooms take
their District's colour.

- **Each room is filled with its District's colour.** The colour is the one beside the District's name in the key.
- **The role colours are gone on a map with Districts.** The words (hub, climax, dead end, entrance) still name
  them, and the key no longer lists the role colours.
- **Every word has a thin dark edge** on a map with Districts, so it reads on any colour.
- **A map with no Districts looks just as it did.**

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Click **Map** once the zone has loaded. The role words are
on the **Gates and pacing** layer, which starts off: turn it on in the map's layer list to see them.

#### 378.1 The busy map from 375.1

Three Districts and 30 rooms ([375.1](../pillars/P-4-true-layout/slices/S-375-map-key/tasks.md)).

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=classic&room_count=30&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2003&generate=1)

- [ ] **[MUST]** Is every room filled with one District's colour, the same colour as the box beside that District's
      name in the key?
- [ ] **[MUST]** Can you read every word on every room (room ids, room types, depth numbers, race and mixed tags)?
- [ ] **[MUST]** Turn on **Gates and pacing**. Does each hub, climax, dead end and entrance still say so in words,
      in plain white, with no role colour on the room?
- [ ] **[MUST]** Is the key free of the old role rows (entrance, hub, climax, dead end)?
- [ ] **[SHOULD]** Turn the **Districts** layer off. Do the rooms go back to one plain grey, and the key's District
      rows go with them? Turn it on again: do the colours come back?
- [ ] **[SHOULD]** Can you tell the three Districts apart at a glance?

#### Known, not this step

- The role words sit on the **Gates and pacing** layer, which starts off, so on a map with Districts the roles show
  only once that layer is on (a follow-up in the
  [step 378 archive](../pillars/P-4-true-layout/slices/S-378-district-fill/archive.md#follow-ups)).
- The **EQ export view** and the plain schematic the quality sweep draws are unchanged.
- A busy map's key still sits beside the zone ([P-4-20](../pillars/P-4-true-layout/OPEN.md#p-4-20)).

<details>
<summary>Reference</summary>

`generators/mapview.py`: on the layered map of a zone of two or more Districts, every room's base fill is the
plain (`standard`) one, and the Districts layer draws each room again (`district-room`, the lower rooms first) with
`fill` its District's key colour at `fill-opacity` 0.35 and a stroke in that colour. The key's District swatch is
drawn the same way (plain fill, the region's 0.12 tint, the room fill), so swatch and room composite to within
2 levels per channel (contrast 1.02:1). The role labels are `#e8eef2`; every `<text>` on the layers (not the EQ
export view) carries a halo, `paint-order="stroke" stroke="#0f0f16" stroke-width="3"`.

Measured on districted seeds 1-40 and seeds 2003 and 1 (traced and failed-trace maps, 84 maps): 1648 District
room fills, every one equal to its District's key colour; 5364 labels over a District room, every one in the halo;
worst label colour against the halo 5.53:1 (the giant race tag, `#7986cb`), room ids 8.7:1, depth numbers 16.3:1.
Without the halo the same labels would read at 1.02 to 3.05:1 at worst, so the halo is what keeps them readable.
No-District seeds 1-40 (graph and classic, traced, failed-trace and schematic, 240 maps): byte-identical. Tests:
`tests/test_mapview_layers.py::test_sweep_the_key_covers_nothing_and_names_districts_as_the_page`,
`::test_a_zone_without_districts_has_no_district_fill_or_halo`.

</details>

## In the RoF2 client

Looks only the game can answer, on the local server ([`docs/GUIDE.md`](../GUIDE.md)). Most also have a browser link to build the zone.

### Step 364: Zone-in marker

[Step 364](../pillars/P-7-engaging/slices/S-364-zone-in-marker/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-364-Req-1](../pillars/P-7-engaging/slices/S-364-zone-in-marker/requirements.md#s-364-req-1) and
[P-7-149](../pillars/P-7-engaging/OPEN.md#p-7-149).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-364-zone-in-marker/cards/03-look.md)).

#### What changed

[Step 346](#step-346-entryways) put the place you zone in at the dead end of a passage, but neither map showed where
that was.

- **The Map marks it.** A small green ring with a dot sits where you land, and the words **zone in** sit next to it.
  The words never cover another label. If there is no room next to the ring, they sit a little way off with a thin
  line back to it.
- **The legend has a row for it**, on the **Way in** layer. Turn that layer off and the ring goes too.
- **The in-game map marks it too**, the way stock maps mark their zone lines: a black point named `Zone_in`.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate
height. Click **Map**. The entryway is the thin passage that leaves the green entrance room and ends nowhere; the
ring should be near its dead end.

#### 364.3 In the game

- The link: build the zone from the 364.1 link, export it, and open it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Open the in-game map.

- [ ] **[SHOULD]** Is there a `Zone_in` label at the spot where you zoned in?
- [ ] **[SHOULD]** Does it read like a stock zone-line label (black, the same size as `to_...` labels)?

#### Known, not this step

- A dungeon's zone line itself (the box at the dead end) is not drawn on either map; only the place you land is.
- A city and an outdoor dungeon have no entryway, so they get no ring
  ([step 346 decision 6](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#decisions)). An outdoor dungeon
  still has its green way-in arrow.

<details>
<summary>Reference</summary>

<details>
<summary>How it works and what the tests check</summary>

- The point both maps mark: [`generators/eqmap.py`](../../generators/eqmap.py) `zone_in_mark`, the spec's safe point
  when it has an entryway (`layout.entryway_of`), with the entryway's floor 5 u under it.
- The Map: [`generators/mapview.py`](../../generators/mapview.py) `_zone_in_marks`, on the `entrance` (Way in)
  layer, placed after every other label. The label search is the room labels' `_grid_spot`
  ([step 353](../pillars/P-7-engaging/slices/S-353-label-speed/archive.md)): the clear spot nearest the ring within
  10 px, else 70 px (with a leader line), else anywhere on the map.
- The in-game map: `eqmap.build_map_file`, a `P` record `Zone_in`, colour 0, 0, 0, size 3, 2 u over the entryway's
  floor, in the depth band holding it. Stock's RoF2 maps mark 241 zone lines `to_<Zone>`; 230 are black and size 3.
- Test: [`tests/test_mapview_layers.py`](../../tests/test_mapview_layers.py)
  `test_the_zone_in_is_marked_on_both_maps`.

Measured on the 50 Map inputs captured in step 353 (graph moderate 12, plain seeds 1-40 and raced seeds
2001-2010):

| | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| Ring at the safe point, on the Map | 40 of 40 | 10 of 10 |
| Label covering another label or the legend | 0 | 0 |
| `Zone_in` point at the safe point, in-game map | 40 of 40 | 10 of 10 |
| Label set far, with a leader line | 2 (seeds 38, 39) | 1 (seed 2008) |
| Maps where another label moved (the legend's new row) | 8 | 7 |

</details>

</details>

### Step 363: Entry light

[Step 363](../pillars/P-7-engaging/slices/S-363-entry-light/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-363-Req-1](../pillars/P-7-engaging/slices/S-363-entry-light/requirements.md#s-363-req-1) and
[S-363-Req-2](../pillars/P-7-engaging/slices/S-363-entry-light/requirements.md#s-363-req-2). It comes from two
open items: the [step 346](#step-346-entryways) entryway has no light, and at
[348.2](../pillars/P-5-look-and-feel/slices/S-348-hanging-props/tasks.md) a wall prop read dark and odd.
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-363-entry-light/cards/03-look.md)).

#### What changed

**A light where you land.** In the real dungeons, most zone-ins have a light close by: in 27 of 35 the spot where you
land is inside a light's reach. Now every entryway has one too. It hangs over the middle of the passage, a few steps
from where you land toward the first room, a little over head height. It has the first room's colour and reaches about
70 units, like the real ones.

**A light over props no light reaches.** If a room has props that no light reaches, the room gets one more light over
them, in the room's own colour. This was rare: one room in the 90 zones we built (raced seed 2003, `room_11`).

**What this does not change in the 3D view.** The 3D view does not light the zone with these lights. It lights
everything with the same sun and fill light, and shows each zone light as a small coloured ball with a faint wire ball
for its reach (the **Lights** overlay). So in the 3D view you check that the ball is there. In the game the light is
real. The dark prop from 348.2 was already inside its room's light: it looked dark in the 3D view because the sun
didn't reach its side (see "Known, not this step").

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Keep **Lights** ticked under **Overlays**. Click **Map** to
find the entryway: the thin passage that leaves `room_0` and ends in a dead end.

#### 363.4 In the game

- The link: build the zone from the 363.1 link, then the 363.3 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** When you zone in, is the passage around you lit, not pitch dark?
- [ ] **[SHOULD]** In the cave's `room_4`, do the props by the walls show their colours?

#### Known, not this step

- **The 3D view doesn't light the zone with its lights.** It shows them as balls. A prop whose side faces away from the
  view's sun stays dark there whatever lights the zone has. Lighting the 3D view by the zone's lights is a follow-up in
  the step's [archive](../pillars/P-7-engaging/slices/S-363-entry-light/archive.md#follow-ups).
- **Nothing here has been looked at in the 3D view or the game yet.** The checks above are what the measurements say.

<details>
<summary>Reference</summary>

<details>
<summary>How it works and the measurements</summary>

- The entry light: [`generators/builder.py`](../../generators/builder.py) `entry_light`, written into the ZON after the
  rooms' own lights as `entry_light`. On the passage's centreline `ENTRY_LIGHT_AHEAD` (20 u) on from the landing toward
  the room, `ENTRY_LIGHT_UP` (1.6 H) over the floor and at least 1 H under the ceiling, reach `ENTRY_LIGHT_RADIUS`
  (70 u), the first room's colour.
- The fill lights: `fill_lights`, after the Props' own lights, as `decor_fill_<n>`. A Prop's middle (halfway up what it
  spans) out of every light's reach gets a light over the ones within 70 u of it, at their middle, at least 1 H over
  the floor and under 3/4 of the room's height, reaching the farthest by 5 u (50 u at the least). A ZON light only,
  never collision.

Stock, 36 Classic to PoP dungeons on `.s3d` (their `lights.wld` point lights), each one's main landing (step 346's
survey):

| | Stock |
|---|---|
| Landings in a light's reach | 27 of 35 |
| The nearest light, landings in reach (p25 / p50 / p75) | 12.4 / 24.9 / 38.8 u away |
| Its height over the floor | 6.7 / 9.8 / 14.7 u (Kael, giants: 44.7) |
| Its reach | 60 / 70 / 75 u |
| Lights reaching the landing | 2 / 4 / 5 |
| Chambers no light reaches | 324 of 2093 (15%); none in 23 of 36 dungeons |

Built with `main.py generate`, Decor normal (plain: graph, moderate, 12 rooms; raced: the same with fortress:giant +
warren:goblin intrusion; cave: the cave theme), before (master `e91d1e82`) and after:

| | Plain, seeds 1-40 | Raced, seeds 2001-2010 | Cave, seeds 1-40 |
|---|---|---|---|
| Entryways | 40 | 10 | 36 |
| Landing in a light's reach, before / after | 16 / 40 | 0 / 10 | 1 / 36 |
| Rooms with props | 381 | 94 | 168 |
| Rooms with a prop out of every light, before / after | 0 / 0 | 1 / 0 (2003 `room_11`, 2 props) | 0 / 0 |
| ZON lights, before / after | 1360 / 1400 | 1631 / 1642 | 200 / 236 |

Seed 1: the landing (-63.5, -216.8, 5), the light (-63.5, -196.8, 9), 20.4 u apart. Seed 2001: the light 33 u over
the floor, 34.4 u from the landing. Cave seed 17: the light 19.7 u from the landing; `room_4`'s own light (reach
132.7 u) already reached all its props before.

</details>

</details>

### Step 349: Prop facing

[Step 349](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-349-Req-1](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/requirements.md#s-349-req-1) and
[S-349-Req-2](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/requirements.md#s-349-req-2). It comes from
[109.1](../pillars/P-5-look-and-feel/slices/S-109-props-kept/tasks.md) (a throne faced away from the way in) and
[106.2](../pillars/P-5-look-and-feel/slices/S-106-decor-data/tasks.md) (chests faced the wall, and chairs in room_0 and room_4
clipped into the centre spot). Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-349-prop-facing/cards/03-look.md)).

#### What changed

**Which side is the front.** We turned every chair, throne and chest as if its front was the same side of the model.
It isn't: some EverQuest models are made facing another way. The stone throne with the two fire posts is made facing
sideways, and so is the grey stone chest. So a throne we turned toward the door sat sideways or with its back to it.
Now each model knows its own front. We learned it two ways. For chairs and thrones, the tall back is the back. For
chests, crates and shelves, the side the real zones put against a wall is the back.

**Thrones face the way in.** The throne behind a boss now faces the door you come in by, even when there was no room
right behind the boss and it had to stand off to one side.

**Chests back to the wall.** A chest, crate, box, shelf or rack near a wall now stands with its back to that wall and
its front to the room. A treasure chest out in the open faces the way in.

**Nothing in the middle spot.** A room's middle thing (a plinth, a pillar, the stone a guard stands by) was checked
only roughly, so a stool or a throne could stick into it a little. Now the whole stool or throne keeps a small gap
from it.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map or the side panel's room list to find the rooms
named in each test.

#### 349.2 The fortress's chests

The fortress of [106.2](../pillars/P-5-look-and-feel/slices/S-106-decor-data/tasks.md). Its armory, **room_3**, has a treasure spot in
its north-west corner with two grey stone chests by it, and two crates and a weapon rack along its walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&decor=normal&seed=2&generate=1)

- [ ] **[MUST]** In room_3, does the chest by the west wall have its back to the wall and its front (the side with the
      latch) to the room?
- [ ] **[MUST]** Does the other chest, out on the floor, face toward the room's door (the south one)?
- [ ] **[SHOULD]** Do the crates and the weapon rack along the walls stand with their backs to the wall?

#### Known, not this step

- **Nothing here has been looked at in the 3D viewer or the client yet.** The fronts were checked by drawing four
  models from each side (the grey stone chest's latch and the fire-post throne's seat are on the side we now call
  the front), not in the viewer.
- **The fortress's throne moved.** In room_4 the old throne stuck into the stone block. Kept off it, that throne no
  longer fits behind the boss, so the room now draws the fire-post throne, which stands on the floor in front of the
  platform, between the door and the boss, facing the door.
- **Chairs that face a wall.** The real zones often set a chair at a table against a wall, so the chair faces the
  wall. For chairs and thrones we trust the model's tall back, not the walls.

<details>
<summary>Reference</summary>

<details>
<summary>Measurements</summary>

Dungeon, fortress and outdoor dungeon, seeds 1-40, Decor normal (built with `main.py generate`, as the page builds),
every floor Prop judged with the catalogue's new `front` (before = master `9a10fbb9`, after = this step):

| | before | after |
|---|---|---|
| thrones facing their room's way in (within 45°) | 65 of 120 | 120 of 120 |
| chests, crates, boxes, shelves, racks by a wall, back to it | 164 of 350 | 363 of 363 |
| floor Props whose plan meets a plinth, pillar or boulder, or covers a POI | 23 (14 furniture) | 0 |

The models' fronts (`scripts/prop_catalogue.py front`): 211 floor models settled, 91 by a seat's back, 120 by stock's
walls; by side -y 76, +x 69, -x 48, +y 18. SLTHRONE101 -y, SCHEST301 -y (28 of 28 stock placements by a wall), NTHRONE
+x.

Outdoor dungeon seed 2 room_4: SLTHRONE101 at (169.3, -53.0), facing the west door (before, at (164.1, -54.0), it faced east,
its back to the door: 160° off). Fortress seed 2: room_0's BOTSTOOLS501 moved from (-20.8, 0.0), 1 u into the plinth, to
(-24.6, 0.1); room_3's SCHEST301s at (200.0, 190.4) facing east (back to the west wall) and (204.3, 184.4) facing the
south door; room_4's NTHRONE (2 u into the plinth) is now SLTHRONE101 at (368.9, 6.3), facing the west door.

</details>

</details>

### Step 346: Entryways

[Step 346](../pillars/P-7-engaging/slices/S-346-entryways/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-346-Req-2](../pillars/P-7-engaging/slices/S-346-entryways/requirements.md#s-346-req-2).
Waiting on your look ([task 4](../pillars/P-7-engaging/slices/S-346-entryways/cards/04-look.md)).

#### What changed

Almost every EverQuest dungeon has an entryway, usually a Z or L shaped passage to the first room;
ours started you inside the first room.

- **Every dungeon has an entryway.** You no longer start inside the first room. You start in a passage that leads to
  it. The passage is shaped like a **Z** or an **L**, about half and half, like the stock dungeons
  ([the survey](../pillars/P-7-engaging/slices/S-346-entryways/design.md#what-stock-does)).
- **It is a dead end behind you.** The far end of the passage is a plain wall. The zone line fills the last bit of it,
  behind where you stand, so you never walk past it to reach the first room.
- **It is the size of the people who built it.** A human dungeon's passage is about 18 u wide and 120 to 270 u long.
  A giant's is about 66 u wide and 440 to 930 u long.
- **It is not a room.** The first room is still the entrance: the pacing and gating notes don't change, and no
  hidden wall, drop or gate is put in the passage.
- **Cities don't get one** (their gate is the way in), nor do outdoor dungeons (you walk in from the ground).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate
height. Click **Map** to see the passage: it is the thin corridor that leaves the green entrance room and goes
nowhere else. Then fly to it in 3D. The 3D view flies through walls and does not start where a player would, so test
346.4 is in the game, on the local server, and tells you where you land.

#### 346.4 Walk in from the zone-in, in the game

- The link: build the zone from the 346.1 link (then 346.2), export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** When you zone in, are you standing in the passage, near its dead end, not in a room?
- [ ] **[MUST]** Is the dead end's wall just behind you (a few steps), with the passage ahead of you?
- [ ] **[MUST]** Walk the passage. Do you reach `room_0` without jumping, sliding or getting stuck?
- [ ] **[MUST]** Do you land on the floor (not fall through it, not stuck in a wall)?
- [ ] **[SHOULD]** Walk back to the dead end. Is it a solid wall you bump into?
- [ ] **[SHOULD]** Is it about as long a walk as the way into Befallen, Unrest or Mistmoore?

If you land somewhere else, say where: the safe point is written in the zone's SQL, and the game may lift you.

#### Known, not this step

- No straight entryways yet: stock has some, mostly short stubs ([follow-up 2](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).
- The passage is level and as tall as other corridors; stock ones are sometimes taller, or climb ([follow-ups 3 and 4](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).
- No door or gate on the passage, and no light in it ([follow-ups 5 and 8](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).
- The **Map** doesn't mark the zone-in yet ([follow-up 6](../pillars/P-7-engaging/slices/S-346-entryways/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

<details>
<summary>How it works and what the tests check</summary>

- The passage: [`generators/layout.py`](../../generators/layout.py) `_add_entryway`, run last in a dungeon's layout
  from its own salted rng. A `CorridorSpec` with `entryway` `"z"` or `"l"` and no `to_room`
  ([`generators/zone_spec.py`](../../generators/zone_spec.py)). Z: the length 20 to 45 H, the jog 0.25 to 0.55 of it,
  the two stubs equal. L: each leg 7 to 23 H. It leaves a wall of the entrance room that has no door, facing away from
  the other rooms first; it keeps half its width from rooms, never crosses a corridor or stairwell, and keeps the walk
  gate's 16 u cell rule.
- Routing: [`generators/routing.py`](../../generators/routing.py) `entry_wall` and `corridor_route` (an L's second leg
  turns by the `entryway` field).
- The end wall: [`generators/geometry.py`](../../generators/geometry.py) `add_end_wall`.
- The safe point: `layout.entryway_landing`, on the passage's line max(15% of its length, 3 H) from the dead end,
  5 u over the floor; [`generators/builder.py`](../../generators/builder.py) puts it back on the built (wound) line.
- The zone line: `layout.entryway_zoneline` (from [`ai/expand.py`](../../ai/expand.py)), 2 H deep against the end
  wall.
- Skipped by the room graph: `layout.room_links` (gates, drops, hidden walls, shafts and the pacing read rooms only).
- The walk gate: [`analyzer/traverse.py`](../../analyzer/traverse.py) `corridor_continuity` walks it from the room to
  its dead end.
- The sidecar's `layout.entryway`: the corridor, shape, legs, length, width, room and wall.
- Tests: [`tests/test_entryway.py`](../../tests/test_entryway.py).

| Seed | Build | Entryway (sidecar) |
|---|---|---|
| 9 | graph, moderate, 12 | Z off `room_0` W, legs 48.6, 50.4, 73.0 u (172.0 u), 18 u wide |
| 1 | the same | L off `room_0` S, legs 123.2, 116.0 u (239.2 u), 18 u wide |
| 2006 | the same, fortress:giant + warren:goblin intrusion | Z off `room_0` W, legs 302.2, 267.3, 149.2 u (718.7 u), 66 u wide |

Re-read on master 2026-12-14 (the server's `/api/generate`, each validated in one attempt): seeds 1, 3 and 2001 now
build an L, a straight passage and an L, so the tests moved to seeds 9, 1 and 2006. Master also builds straight,
winding and U passages.

Measured over graph moderate 12, seeds 1-40, and the raced build, seeds 2001-2010 (`generate_validated`: the walk
gate with corridor continuity, rof2check), before and after this step:

| | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| Entryways | 40 of 40: Z 19, L 21 | 10 of 10: Z 5, L 5 |
| Length, width | 122.6 to 267.0 u (20 to 45 H), median 212.9; 18 u | 443.3 to 926.8 u, median 646.2; 66 u |
| Safe point in the passage | 40 of 40 (one under a room 102 u over it) | 10 of 10 |
| Built first try, before and after | 40 and 40 | 10 and 10 |
| Rooms reached, before and after | 480/480 and 480/480 | 120/120 and 120/120 |
| Corridors continuous, rof2check | 40, 40 | 10, 10 |
| Pacing (depths and roles) unchanged | 40 of 40 | 10 of 10 |

</details>

</details>

### Step 340: Hidden wall ends

[Step 340](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md). It fixes what you saw at
[step 329](../pillars/P-7-engaging/slices/S-329-hidden-walls-build/tasks.md), for
[S-340-Req-1](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/requirements.md#s-340-req-1),
[S-340-Req-2](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/requirements.md#s-340-req-2) and
[S-340-Req-3](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/requirements.md#s-340-req-3).
Waiting on your look ([task 3](../pillars/P-7-engaging/slices/S-340-hidden-wall-ends/cards/03-look.md)).

#### What changed

A one-way wall didn't show on the map. Once you pass through one, it should look like solid wall,
and a back door into a room should be hidden at both ends of its passage.

- **The map shows one-way walls.** On the **Map**, a one-way hidden wall is now **pink**, thicker than the gold
  two-way ones, with a big arrow through it that points the way you can walk. The key lists it as "one-way hidden
  wall".
- **A one-way wall is a wall from both sides.** Before, you could see through it from the corridor (an open
  doorway). Now it looks like plain wall from both sides. You walk through it one way. Once you are through, the
  wall behind you is solid: you bump into it and can't go back that way.
- **A back door is hidden at both ends.** A shortcut or a back way into the boss room now has a hidden wall at
  **each** end of its corridor, so neither room shows a doorway. A one-way back door lets you in at one end and out
  at the other, and is solid behind you both times. A secret room still has one hidden wall, at the room you find it
  from.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link builds a 12-room graph dungeon with moderate height
and many hidden walls. Click **Map** to find the corridor and rooms named in each test, then fly there in 3D. The 3D
view flies through walls, so it can only show you how a wall looks; test 340.4 is in the game, on the local server,
and tells you which way you can walk.

#### 340.4 Walk a one-way wall in the game

- The link: build the zone from the 340.1 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone).

- [ ] **[MUST]** In `room_9`, walk into `corr_2`'s wall. Do you pass through into the corridor?
- [ ] **[MUST]** Turn round and walk back. Do you bump into a solid wall?
- [ ] **[MUST]** Walk to the far end and into `room_4`'s wall. Do you pass through into `room_4`?
- [ ] **[MUST]** From `room_4`, walk back into that spot. Is it solid?
- [ ] **[MUST]** Walk `corr_9` (in `room_1`, the secret room's wall) both ways. Do you pass through both ways?
- [ ] **[SHOULD]** On the in-game map (**Ctrl+M**), is a wall line drawn across each hidden doorway, both ends of `corr_2` too?

If the game lets you walk back through a one-way wall, or blocks you going in, say which: the game then treats a
wall's two sides alike, and a one-way wall needs another build.

#### Known, not this step

- A one-way wall you can see through from one side (step 329's kind) is not offered any more. A prompt asking for a
  visible one isn't read yet.
- The walk check in the build reads a one-way wall as open both ways; which way it is walked is kept by the room graph
  (the never-a-trap check and the key check), as at step 329.
- The server's map is built from the solid faces too, so NPCs are blocked by a one-way wall both ways.

<details>
<summary>Reference</summary>

<details>
<summary>How it works and what the tests check</summary>

- The panel: [`generators/geometry.py`](../../generators/geometry.py) `add_hidden_wall`. Two planes 2 u apart in
  `hidden_<wall>`, the wall's texture. Two-way: both passable. One way (flat corridor, `layout.panel_arc`, walked into
  the `end` room): the plane facing the way in passable, the far plane solid (`flags` 0). A drop's panel stays both
  passable at the drop's upper end. `hidden_ends`: a `shortcut` or `climax` panel (`HIDDEN_BACK_DOORS`) fills both
  doorways; `secret`, `link` and `drop` one.
- The placement: [`generators/layout.py`](../../generators/layout.py) `_place_hidden_walls` takes a back door only
  when both its doorways are clear of other doors (`hidden_doorway_clear`); `hidden_ways`, `hidden_solvable`,
  `gate_oneway` and [`generators/edits.py`](../../generators/edits.py) `solvable` read the one way as before.
- The walk gate: [`analyzer/traverse.py`](../../analyzer/traverse.py) `build_walk_surface` never reads a `hidden_`
  face as a wall (`_hidden_faces`), so a one-way panel's solid far face reads open, as every panel read at step 329.
- The maps: [`generators/mapview.py`](../../generators/mapview.py) `_hidden_marks` (one record per panel from
  `hidden_records`; one way in `_ONE_WAY_STROKE` with an arrow out of or into its room), the key row;
  [`generators/eqmap.py`](../../generators/eqmap.py) a wall line across each panel's doorway. The sidecar's
  `hidden_walls` has one record per panel, `end` naming its doorway.
- Tests: [`tests/test_hidden_walls.py`](../../tests/test_hidden_walls.py).

| Seed | Build | Hidden walls (sidecar, one record per panel) |
|---|---|---|
| 6 | graph, moderate, 12, many | `corr_2` shortcut, one way `room_9` to `room_4`, panels in `room_9` and `room_4`; `corr_9` secret, in `room_1` |
| 16 | the same | `corr_0` shortcut, two way, panels in `room_8` and `room_9` |
| 2002 | the same, fortress:giant + warren:goblin intrusion | `corr_2` climax, two way, panels in `room_11` (the boss room) and `room_10` |

Re-read on master 2026-12-14 (the server's `/api/generate`, each validated in one attempt): seed 6 is unchanged; seed 7
now has only a one-way shortcut (`corr_8`, `room_9` to `room_7`) and seed 2001 only a `link` wall, so 340.3 moved to
seeds 16 and 2002. Each of `room_8`, `room_9`, `room_10` and `room_11` there keeps another corridor with no hidden wall.

Measured over graph moderate 12, seeds 1-40, and the raced build, seeds 2001-2010 (builds, the walk gate with corridor
continuity, rof2check and `edits.solvable`):

| Level | Plain, seeds 1-40 | Raced, seeds 2001-2010 |
|---|---|---|
| few | 13 corridors in 13 zones (secret 7, shortcut 6), 2 one way; 6 back doors, all hidden at both ends | 3 in 2 zones (climax 1, shortcut 1, drop 1), 2 one way; 2 back doors, both ends |
| many | 39 in 30 zones (secret 17, shortcut 22), 12 one way; 22 back doors, all both ends (12 one way) | 19 in 9 zones (climax 5, shortcut 8, secret 4, drop 1, link 1), 7 one way; 13 back doors, both ends (6 one way) |

Every build: walk gate 40/40 and 10/10 (rooms 480/480 and 120/120), rof2check 40/40 and 10/10, solvable 40/40 and
10/10.

</details>

</details>

### Step 326: Zone walls build

[Step 326](../pillars/P-8-world/slices/S-326-zone-walls-build/tasks.md) is part of
[P-8, World](../pillars/P-8-world/PLAN.md). It builds what the
[step 324 design](../pillars/P-8-world/slices/S-324-zone-line-walls/design.md#what-a-build-must-learn) found, for
[S-326-Req-1](../pillars/P-8-world/slices/S-326-zone-walls-build/requirements.md#s-326-req-1) to
[S-326-Req-3](../pillars/P-8-world/slices/S-326-zone-walls-build/requirements.md#s-326-req-3).
Waiting on your look ([task 5](../pillars/P-8-world/slices/S-326-zone-walls-build/cards/05-look.md)).

#### What changed

An outdoor zone can now end at an invisible wall, the way the Karanas do. The land goes on past the wall as
open scenery, so the zone looks bigger than the part you can walk.

There is a new kind of edge, **vista**: open plains past an invisible wall. A river edge is now sealed by a
real invisible wall at the water's edge, not just a marked box. A zone line gets a wall just past it, so the
road seems to keep going and you zone before you reach the wall. The zone also gets an invisible ceiling and
floor.

The maps stop at the walls, and each zone line is drawn on its wall.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Test 326.1 is in the game, on the local server; the
others are links.

#### 326.1 Does the invisible wall work in the game?

This is the big one. The browser view flies, so it can't tell if a wall stops you. Only the game can. We
don't yet know which of two hidden looks the game treats as a solid, unseen wall, so this test tries both.

- The link: build the zone from the 326.2 link, export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Then ask the lead for the second build (the same zone with
  the wall's look switched to the other one) and walk that too.

- [ ] **[MUST]** Walk east across the plain to where the land keeps going. Does something you can't see stop you?
- [ ] **[MUST]** Is the wall truly invisible (no grey or black sheet, no shimmer) when you look at it and
      through it?
- [ ] **[MUST]** Walk north up to the zone line. Do you zone before anything stops you?
- [ ] **[MUST]** Run, jump and back into the wall from a few angles. Does it hold every time?
- [ ] **[SHOULD]** Jump as high as you can near the wall, or levitate. Does it still hold, up to the ceiling?
- [ ] **[SHOULD]** Say which of the two builds passed: the first (Boundary) or the second (Alpha), or both.

#### 326.2 A plain that goes on past a wall

A wilderness zone with a zone line to the north and a vista to the east. The ground runs on east past the
wall as open plain.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:vista&seed=31337&generate=1)

- [ ] **[MUST]** Fly east. Does the plain keep going past where you could walk, with no cliff or mountain to
      close it off?
- [ ] **[MUST]** Is there nothing to see where the wall stands (it is left out of the view)?
- [ ] **[MUST]** Click **Map**. Does the outline stop at a straight line on the east side, short of the
      land's end?
- [ ] **[MUST]** On the map, is the zone line drawn as a blue line across the north side, on the wall?
- [ ] **[SHOULD]** Does the land past the wall look like the land inside it (same grass, no seam at the wall)?

#### 326.3 A river and a zone line

A small wilderness zone with a river to the east and a zone line to the north.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=E:river,N:zoneline&seed=7&generate=1)

- [ ] **[MUST]** Click **Map**. Does the outline stop at the river's edge on the east?
- [ ] **[MUST]** Fly north up the road. Does the yellow zone line box sit across the road a little before the
      land ends, with a short stretch of road past it?
- [ ] **[SHOULD]** Does the river still look the same as before this step?

#### Known, not this step

- The 3D view can't show the hidden walls, ceiling and floor; a switch to show them is a follow-up in the
  slice's [archive](../pillars/P-8-world/slices/S-326-zone-walls-build/archive.md#follow-ups).
- The road past a zone line's wall is short (about 120 u, the design asks for 200 u or more); also a
  follow-up in the [archive](../pillars/P-8-world/slices/S-326-zone-walls-build/archive.md#follow-ups).
- The planner never picks a vista on its own yet; you choose it from the edge controls.

<details>
<summary>Reference</summary>

Code: `generators/wilderness/bowl.py` (`zone_walls`, `wall_lines`, `add_shell`, `_zoneline_gate`,
`check_bowl`), `generators/wilderness/matrix.py` (`vista`, `VISTA_CELLS`), `generators/wilderness/synth.py`
(`_past_walls_mask`), `generators/textures/library.py` (`HIDDEN_MATERIAL` = `zone_shell`, `HIDDEN_SHADER` =
`Boundary.fx`, `HIDDEN_TEXTURE`), `analyzer/traverse.py` (`_standing_walls`, `_welds_through_walls`),
`generators/eqmap.py` (`zoneline_marks`, `ZONELINE_COLOUR`), `generators/mapview.py` (the `zoneline` line).

The second build for 326.1: set `HIDDEN_SHADER` in `generators/textures/library.py` to `Alpha_MaxCB1.fx`
(`core.ter.SHADER_ALPHA`), the texture stays the clear 8 x 8 `zone_shell.dds`.

| Seed, edges | Terrain (u) | Lid / floor | Walls | Play area |
|---|---|---|---|---|
| 31337, N zoneline, E vista | 10720 x 8160 | 847.1 / -243.0 | N at y 4195 (10040 u), E at x 5035 (8000 u), 1090 u tall | 90.1% of the walkable ground |
| 224, S zoneline, W vista | 9920 x 6560 | 834.8 / -246.0 | S at y -2935 (9240 u), W at x -3990 (6400 u), 1081 u tall | 88.8% |
| 7, E river, N zoneline | 4640 x 4480 | 847.4 / -247.8 | N at y 2240 (4440 u), E at x 2285 (4320 u), 1095 u tall | 88.7% |

Stock's median play share is 76%. The zone line's `ATP` gate runs from 50 u in front of its wall to 80 u past
it, 300 u tall (seed 31337: y 4145 to 4275, z 0 to 300).

</details>

### Step 242: Ladder model

[Step 242](../pillars/P-2-traversable/slices/S-242-ladder-model/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It builds the ladder that
[step 240](../pillars/P-2-traversable/slices/S-240-ladders/design.md) designed, for
[S-242-Req-1](../pillars/P-2-traversable/slices/S-242-ladder-model/requirements.md#s-242-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-242-ladder-model/cards/03-look.md)).

#### What changed

EverQuest often uses a ladder to get you up to a ledge or through a hole in the floor above. Step 240 found that the
game does not climb a ladder by its shape. It climbs it because of the ladder's **name**: a model whose name starts
`OBJ_LADDER`. Newer ladders also carry a see-through board over their rungs, so you slide up a flat face instead of
catching on each rung.

This step makes our own ladder: two rails and rungs, our own wood, the name the game looks for, and the see-through
board (or not, to compare). Nothing in the generator places ladders yet. A small test zone puts eleven of them in one
room so you can try them in the real game. What you find decides how the generator builds ladders
([P-2-100](../pillars/P-2-traversable/OPEN.md#p-2-100), [P-2-101](../pillars/P-2-traversable/OPEN.md#p-2-101)).

#### How to test

These tests are in the RoF2 **test** client on the local EQEmu server, not on the web page. Setting the server up is in
[the server guide](../GUIDE.md). You need the server running and a GM account
([the guide, part 3](../GUIDE.md#3-point-a-client-at-it)). Work only in the test client, `F:\emu\rof2_client`, never
in `F:\everquest_rof2`.

1. **Make the zone.** In the repo, run `python scripts/ladder_test_zone.py`. It writes four files into
   `output\ladder_test\arena\`: `arena.eqg` (the zone), `arena.sql` (the server rows), `arena.zone.json` (notes) and
   `INSTALL.txt` (these steps, and the spots below).
2. **The client.** In `F:\emu\rof2_client`, move these out to a safe folder (skip any that aren't there):
   `arena.eqg`, `arena.zon`, `arena.s3d`, `arena_obj.s3d`, `arena_EnvironmentEmitters.txt`. Keep `arena_chr.s3d` and
   `arena_chr.txt`. Then copy the new `arena.eqg` in.
3. **The server's maps.** In `F:\emu\server`, move these out to a safe folder: `maps\base\arena.map`,
   `maps\nav\arena.nav`, `maps\water\arena.wtr`. If you did steps 2 and 3 for an earlier export, they are already out.
4. **The server's rows.** Back up the `arena` zone row and its doors rows (the top of `arena.sql` says which). Then
   run the script with the database user and name from the server's `eqemu_config.json`:
   `mysql -u <user> -p <database> < arena.sql`. It sets the safe point, a dungeon's sky and fog, and removes arena's
   doors.
5. **Go in.** Restart the server, or type `#reload zone arena` in game. Then `#zone arena`. You arrive in the middle of
   a stone room. Turn GM speed off (`#gmspeed off`) and don't fly.
6. **Each ladder** has a number on a sign beside it. To reach one, type its **foot** `#goto` from the list below, walk
   into the ladder and hold forward. The **top** `#goto` puts you on the floor above, to try climbing down.
7. **To undo:** move the stock files back and restore the rows from your backup.

The room: the north side has a stone **ledge** 20 u high (west half) and 40 u high (east half), with ladders against
its face. The south side has two wooden **lofts**, 20 u and 40 u up, each with square **hatches**: holes in the loft
floor with a ladder standing up through them. A fall from the 40 u ledge or loft may hurt: climb down, or use a
`#goto`.

| Sign | What | Foot `#goto` | Top `#goto` |
|---|---|---|---|
| 1 | ledge 20 u, upright, board | `#goto 15 89.6 5` | `#goto 15 100 25` |
| 2 | ledge 20 u, upright, no board | `#goto 35 89.6 5` | `#goto 35 100 25` |
| 3 | ledge 20 u, leaning, board | `#goto 55 85.3 5` | `#goto 55 100 25` |
| 4 | ledge 20 u, leaning, no board | `#goto 75 85.3 5` | `#goto 75 100 25` |
| 5 | ledge 40 u, upright, board | `#goto 120 89.6 5` | `#goto 120 100 45` |
| 6 | ledge 40 u, leaning, board | `#goto 145 81.1 5` | `#goto 145 100 45` |
| 7 | ledge 40 u, upright, no board | `#goto 170 89.6 5` | `#goto 170 100 45` |
| 8 | hatch 20 u, upright, board | `#goto 25 17.4 5` | `#goto 25 7 25` |
| 9 | hatch 20 u, upright, no board | `#goto 65 17.4 5` | `#goto 65 7 25` |
| 10 | hatch 40 u, upright, board | `#goto 135 17.4 5` | `#goto 135 7 45` |
| 11 | hatch 40 u, upright, no board | `#goto 170 17.4 5` | `#goto 170 7 45` |

#### 242.1 The zone loads

The new zone loads in place of the arena, with its ladders standing where they should.

- Open: the test client, `#zone arena` (steps 1 to 5 above).

- [ ] **[MUST]** Does the client's `Logs\dbg.txt` say `Loaded arena.EQG.`, and do you arrive standing on a stone floor
      (not falling)?
- [ ] **[MUST]** Do you see eleven wooden ladders, each with a numbered sign beside it?
- [ ] **[MUST]** Do you see the rungs plainly, with no grey or white board over them on the ladders with a board (1,
      3, 5, 6, 8 and 10)?
- [ ] **[SHOULD]** Do the ladders look like wood, about as wide as you are?

#### 242.2 A ladder with the board climbs

The main question: does the game climb our ladder because of its name? Try ladder 1 first.

- Open: the test client, ladder 1 (`#goto 15 89.6 5`), then 5, 8 and 10.

- [ ] **[MUST]** At ladder 1, walk into it and hold forward. Do you climb up it (the climbing pose, moving up), not
      just stand stuck against it?
- [ ] **[MUST]** At the top, do you get off onto the ledge by holding forward?
- [ ] **[MUST]** At the top, how far above the ledge's floor are you when the climb ends? Say: about level, a little
      above (a step), or well above (you drop onto it). Or do you stop below the edge and can't get off?
- [ ] **[MUST]** Do ladders 5 (40 u ledge), 8 (20 u hatch) and 10 (40 u hatch) climb the same way?
- [ ] **[MUST]** At a hatch (8 or 10), do you come up through the hole and step off onto the loft?
- [ ] **[SHOULD]** From the top `#goto`, walk back to the ladder. Can you climb down it?

#### 242.3 A ladder without the board

The same ladders with no see-through board, to learn whether the board matters.

- Open: the test client, ladders 2, 7, 9 and 11.

- [ ] **[MUST]** Does ladder 2 climb, as ladder 1 did?
- [ ] **[MUST]** Do ladders 7, 9 and 11 climb?
- [ ] **[SHOULD]** Does climbing feel the same as with the board, or do you catch or stutter on the rungs?

#### 242.4 A leaning ladder

Old zones lean many ladders against a ledge. Ladders 3, 4 and 6 lean 12 degrees, their tops against the ledge.

- Open: the test client, ladders 3, 4 and 6.

- [ ] **[MUST]** Does each lean toward the ledge, its top touching the edge (not leaning sideways or away)?
- [ ] **[MUST]** Does ladder 3 climb?
- [ ] **[MUST]** Do ladders 4 (no board) and 6 (40 u) climb?
- [ ] **[SHOULD]** At the top, do you get off onto the ledge as easily as from an upright ladder?

#### Known, not this step

- The generator doesn't place ladders in its zones yet, and the walk check doesn't know them
  ([P-2-100](../pillars/P-2-traversable/OPEN.md#p-2-100)).
- The server's NPCs can't use a ladder: nothing writes a path link for one
  ([step 240's design](../pillars/P-2-traversable/slices/S-240-ladders/design.md#what-the-eqemu-server-makes-of-it)).
- The zone has no server maps, so NPCs here would have no line of sight ([P-3-6](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)).

<details>
<summary>Reference</summary>

- Made by `python scripts/ladder_test_zone.py` ([`scripts/ladder_test_zone.py`](../../scripts/ladder_test_zone.py));
  the model is [`generators/ladder.py`](../../generators/ladder.py). Options: `--shortname <zone>` (default `arena`),
  `--seed N` (the textures only; default 242).
- Room 200 x 120 u, floor 0, ceiling 70. Ledge face at y 95 (20 u for x 0-100, 40 u for x 100-200). Lofts from the
  south wall to y 30, 2 u thick, tops at 20 (x 0-95) and 40 (x 105-200); hatches 7 x 8 u (y 12-20), each ladder
  against the hole's south edge. Safe point (100, 62, 5).
- Model: `obj_ladder_human_<length in tenths>[_bare].mod`, ZON name upper case (`OBJ_LADDER_HUMAN_0201.MOD`, as stock's
  `OBJ_LADDER_D.MOD`), instance `<stem><nn>`. 3.5 u wide, 0.7 u deep, rails 0.35 u, rungs 0.25 u every 1.75 u, the top
  rung at the top; every face solid. Board: a 0.3 u box over the rung face, `Alpha_MaxCB1.fx` over an all-clear 8 x 8
  texture. Wood: our Site timber texture.
- Lengths: upright 20.1 and 40.1 u (top 0.1 u over the upper floor, stock's median); leaning 12 degrees 20.55 and
  41.0 u. The lean is the ZON's roll (-0.209 rad), read as `analyzer.footprints._rotation` reads it; a sideways lean
  in the client means the client reads the tilt fields another way.
- Backs stand 0.05 u off the face they reach. `#goto` spots are 5 u in front of the foot and 5 u past the face on the
  upper floor, 5 u up.
- The ZON is version 1 ([LESSONS](../LESSONS.md), "File formats"). The archive passes the Format_Checker as `arena`
  before the SQL is written.

</details>

### Step 224: Sharp pixels

[Step 224](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-224-Req-1](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/requirements.md#s-224-req-1). It fixes
[P-5-84](../pillars/P-5-look-and-feel/OPEN.md#p-5-84) and [P-5-88](../pillars/P-5-look-and-feel/OPEN.md#p-5-88).
Waiting on your look ([task 3](../pillars/P-5-look-and-feel/slices/S-224-sharp-pixels/cards/03-look.md)).

#### What changed

Since [step 219](../pillars/P-5-look-and-feel/slices/S-219-library-textures/tasks.md), outdoor ground is drawn from a pixel-art pack. Up close, the viewer
smoothed those pixels, so grass and dirt went blurry when you walked right up to them. Now the viewer keeps each pixel
a crisp square up close, the way the art was drawn. Far away it still blends them, so distant ground doesn't sparkle
or crawl as you move. The zone's notes file also says which pack picture each texture came from.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). This test works on the normal look server.

#### 224.1 Outdoor ground up close and far away

A small plains zone with a river on its east edge and a zone line to the north.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:river&seed=224&generate=1)

- [ ] **[MUST]** Press **Q** to sink down to the grass near the start and look at it from very close. Are the
      pixels crisp little squares, not a soft blur?
- [ ] **[MUST]** Walk up close to a steep rock slope. Is the rock crisp up close too?
- [ ] **[MUST]** Rise up high with **E** and look out across the zone. Does the far ground look calm, with no
      sparkle, shimmer or crawling patterns as you move?
- [ ] **[SHOULD]** At normal walking height, does the ground look like pixel-art grass and dirt, and better than the
      smooth look of [step 219](../pillars/P-5-look-and-feel/slices/S-219-library-textures/tasks.md)?
- [ ] **[SHOULD]** Do the trees, the sky and anything else that isn't pack ground look the same as before?

#### Known, not this step

- Lava keeps its labelled placeholder: the pack has no lava texture ([P-5-85](../pillars/P-5-look-and-feel/OPEN.md#p-5-85)).
- The water's surface in the viewer is its own moving picture ([step 51](../pillars/P-5-look-and-feel/slices/S-51-preview-water/tasks.md)), so
  it stays smooth.
- The RoF2 client filters textures its own way; this only changes the browser preview.

<details>
<summary>Reference</summary>

- GLB: every material whose Texture_Mode is `library` has its base-colour texture point at one sampler,
  `magFilter` 9728 (NEAREST), `minFilter` 9987 (LINEAR_MIPMAP_LINEAR), `wrapS`/`wrapT` 10497 (REPEAT)
  (`NEAREST_SAMPLER` in `core/eqg.py`). Every other texture has no sampler, so the glTF default (linear, mipmapped,
  repeat) applies as before. The `.eqg` is unchanged.
- Viewer: three.js's GLTFLoader reads the sampler; `web/src/scene.ts` only sets anisotropy and doesn't override the
  filters.
- Sidecar: each `library` entry in the Texture_Manifest (`textures`) has `library_png`, the pack PNG's path from the
  repo root, for example `assets/textures/kenney-retro-fantasy/floor_ground_grass.png`.

</details>

### Step 126: Stair follow-ups

[Step 126](../pillars/P-2-traversable/slices/S-126-stair-followups/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It picks up what
[step 118's stair towers](../pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md) left: spirals had all but gone
([P-2-39](../pillars/P-2-traversable/OPEN.md#p-2-39)), climbs a little too short to stack still ran their flights in
a line ([P-2-42](../pillars/P-2-traversable/OPEN.md#p-2-42)), and a stair walked down had a riser less room over
each step ([P-2-43](../pillars/P-2-traversable/OPEN.md#p-2-43)), for
[S-126-Req-1](../pillars/P-2-traversable/slices/S-126-stair-followups/requirements.md#s-126-req-1) and
[S-126-Req-2](../pillars/P-2-traversable/slices/S-126-stair-followups/requirements.md#s-126-req-2).

#### What changed

A spiral stair can now go round more than once, its steps passing over the steps below like a tower's, so it fits in
a small square stairwell. About one stair in ten is now a spiral, close to the stock dungeons. A stair whose flights
are a little too short to stack in a plain tower now stacks anyway: each flight starts one step sooner than the one
under it, so there is still room over your head. And a stair walked down now has the same room over your head as one
walked up. The stair towers you liked are built as before.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

#### 126.1 A spiral that goes round four times

A human dungeon of 12 rooms. The stair from room_1 up to room_2 climbs about 17 human heights round a center post.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=4&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1 and room_2. Is the stair between them labelled "spiral"?
- [ ] **[MUST]** Walk up the stair from room_1 to room_2 and back down. Can you do it without jumping or falling?
- [ ] **[MUST]** Does it go round the center post more than once, with the steps of the next turn over your head?
- [ ] **[MUST]** On every step, is there room over your head, with the turn above closed off by a ceiling (no gap
      where you can see or fall into it)?
- [ ] **[MUST]** Where the stair leaves the corridor at the bottom and the top, is the wall closed round it (no
      gap to the outside, and no opening into the corridor on the turns in between)?
- [ ] **[SHOULD]** Does it look like a spiral stair someone built in a tower?

#### 126.2 A tower whose flights start a step apart

A human dungeon of 12 rooms at Dramatic. The stair from room_9 up to room_8 is a tower whose flights are a little too
short to stack straight over each other, so each one starts a step sooner than the one below.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=6&generate=1)

- [ ] **[MUST]** Use **Map** to find room_9 and room_8. Is the stair between them labelled "stair tower"?
- [ ] **[MUST]** Walk up it from room_9 to room_8 and back down. Can you do it without jumping or falling, turning at
      every landing?
- [ ] **[MUST]** Is there room over your head all the way, on the steps and the landings?
- [ ] **[SHOULD]** Does it still look like the stair towers of [step 118](../pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md), just a few steps
      longer?

#### 126.3 Room over your head walking down

The same dungeon as 126.2. The stair from room_5 down to room_4 is a tower walked down.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=6&generate=1)

- [ ] **[MUST]** Walk down the stair from room_5 to room_4. Is there as much room over your head at the end of each
      step as at its start, as when you walk up?
- [ ] **[MUST]** Where a flight walked down meets its landing, is the step in the ceiling closed by a wall (no gap)?

#### Known, not this step

- A human climb of about 24-32 units still keeps its flights in a line in each lane: its flights are too short to
  stack even a step apart ([archive follow-up](../pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups)).
- Stock dungeons also build about a third of their big climbs straight and a third turning a quarter at each landing;
  ours fold almost every big climb ([archive follow-up](../pillars/P-2-traversable/slices/S-126-stair-followups/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`spiral_pick`, `SPIRAL_SHARE`, `_spiral_radius`, `spiral_clears`, `_spiral_axis`,
`_layout_spiral`, `spiral_steps`, `spiral_lid`; `tower_clears` with `stagger`, `tower_starts`, `tower_pieces`,
`_fold_walk`; `_stair_flight`'s lid and lintel).

Builds (validated in one attempt at the link's seed):

| Test | Build | Climbs (corridor, rooms, shape) |
|---|---|---|
| 126.1 | dungeon, 12 rooms, seed 4 | corr_1 room_1→room_2 spiral, 102 u, 10 flights, 4 turns in a 42 u square; corr_4 room_7→room_9 tower, 10 flights; corr_7 room_8→room_10 tower, 8 flights |
| 126.2, 126.3 | dungeon, 12 rooms, Dramatic, seed 6 | corr_10 room_9→room_8 short tower, 97.8 u, 10 flights (4-5 risers of 2.0 u), staggered 12 u, a 59.6 u stairwell; corr_1 room_5→room_4 tower walked down, 102 u; corr_2 room_5→room_9 tower walked down, 204 u, 18 flights |

The stair sweep: dungeon, temple and fortress, seeds 1-40, moderate and dramatic (240 builds), before (master
2b2ec505) and after this step. Every build passes the walk gate both times.

| | Before | After | Stock (big climbs) |
|---|---|---|---|
| Shapes (dry stairs) | 515 towers, 2 in lanes | 462 towers (4 short), 57 spirals | |
| Spiral share | 0 % | 11 % | 7 % |
| Spiral turns / square | none | 4 (53), 5 (4) / 42 u | 284 / 434 / 933 deg (p10/50/90) / 46 u p50 |
| Stairwell depth (towers, lanes; min / median / max) | 41 / 54 / 145 u | 41 / 54 / 63 u | |
| Riser height (min / median / max) | 1.95 / 2.00 / 2.00 u | 1.96 / 2.00 / 2.00 u | 1 / 1 / 2 u (p10/50/90) |
| Least headroom over the walk, less the corridor's height, up | 0 u | 0 u | |
| The same, down | −2.0 / −1.92 / −1.87 u | 0 u | |

Tests: `tests/test_stair_geometry.py` (`test_long_climb_rests_at_landings`, `test_tower_has_headroom_over_every_floor`,
`test_spiral_built_as_planned_and_passes_the_gate`, `test_a_tall_spiral_turns_four_times`,
`test_spiral_has_headroom_over_every_floor`, `test_spiral_where_the_switchback_overlaps_or_at_stock_share`,
`check_stair`'s headroom).

</details>

### Step 105: Door fit

[Step 105](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It fixes
[P-3-14](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-14), for
[S-105-Req-1](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/requirements.md#s-105-req-1).

#### What changed

Each locked doorway now gets the stock door closest to its own size, not just its shape. Before,
a giant's huge doorway could get a small door blown up six and a half times, so its boards and
nails looked giant and blurry. Now it gets the biggest door its theme has, blown up much less.
Doors are still a little taller than their doorways, with the extra part under the floor
([P-5-55](../pillars/P-5-look-and-feel/OPEN.md#p-5-55)).

#### How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Click the test's **Link to test** to build the zone, as in
   [How to run a test](README.md#how-to-run-a-test).
2. In the side panel's **Export** row, leave the target at **arena** and press
   **Export to arena**. The files land in the build's `export/arena/` folder.
3. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): move the
   stock files aside once, copy the new ones in, and apply `arena.sql` to the `peq` database.
   Keep the dump of the Arena's `zone` and `doors` rows from the first time: it is the undo.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`.

Use the build's **Map** to find the doors: each one sits where a locked hall meets a room.

#### 105.1 A giant's door

A fortress built for giants. Its locked doorways are huge, and each should hold one big door
from Chardok, not a small door stretched to fit.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&dungeon_race=giant&locks=2&seed=105&generate=1)

- [ ] **[MUST]** Do you see a door in each locked doorway (not an empty hole, and not floating
      in the room)?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap a
      player could squeeze through?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Up close, do the door's boards and bands look sharp enough, not smeared like a
      tiny picture blown up?
- [ ] **[SHOULD]** Does it look like a door a giant's fort would have?

#### 105.2 A human's door

The same fortress for people. Its doorways are a person's size, and each should hold the same
Chardok door at about its own size.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&locks=2&seed=105&generate=1)

- [ ] **[MUST]** Do you see a door in each locked doorway?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Does the door look about the size of a stock door in a classic zone (a
      player comes up to a bit over half its height)?

#### Known, not this step

- Doors are about a fifth taller than their doorways for most themes, because the doorways are
  wider than they are tall and stock doors are square. The extra part is under the floor
  ([P-5-55](../pillars/P-5-look-and-feel/OPEN.md#p-5-55),
  [S-84 archive](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md), decision 3).
- A lava forge has only small doors, so a giant's lava forge still blows one up six and a half
  times ([S-105 archive](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/archive.md),
  follow-ups).
- Keys are placeholders, so no player can open the doors yet ([S-17 Export](../pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md)).

<details>
<summary>Reference</summary>

The doors come from `rules/doors/catalogue.json` and `generators/doors.py` `pick`, which now ranks
by `stretch`: the log of the door's scale either way plus the log of its height over the
doorway's ([S-105 archive](../pillars/P-3-rof2-eqemu/slices/S-105-door-fit/archive.md)).

| Test | Doorways | Door before (step 55) | Door now |
|---|---|---|---|
| 105.1 | two, 66 x 55 | `OBJ_KNDOOR102` (10 wide), 1 leaf, `size` 660, height ratio 1.20 | `OBJ_CDDOOR102` (20 wide, Chardok), 1 leaf, `size` 330, height ratio 1.20 |
| 105.2 | two, 18 x 15 | `OBJ_KNDOOR102`, 1 leaf, `size` 180, height ratio 1.20 | `OBJ_CDDOOR102`, 1 leaf, `size` 90, height ratio 1.20 |

To see what the SQL set, in the `peq` database:

```sql
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size FROM doors
WHERE zone='arena' AND version=0 ORDER BY doorid;
```

</details>

### Step 102: Stair labels

[Step 102](../pillars/P-2-traversable/slices/S-102-stair-labels/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It fixes
[P-2-29](../pillars/P-2-traversable/OPEN.md#p-2-29) and [P-2-30](../pillars/P-2-traversable/OPEN.md#p-2-30), for
[S-102-Req-1](../pillars/P-2-traversable/slices/S-102-stair-labels/requirements.md#s-102-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-102-stair-labels/cards/03-look.md)).

#### What changed

Since [step 90](#step-90-stair-maps) each stair has a name on two maps: a small yellow word on the page's map, and a
small blue-green label in the map files the game reads. Two copies of the same rule worked out where those go. Now
one rule does it for both, so the two maps always agree.

The game's map is split into layers, one for each floor height. A stair that climbs from one floor to another used to
get its label on one layer only. Now it gets a label on every layer it passes through, so you see it from the top
floor and from the bottom floor.

#### How to test

Test 102.1 is on the page: follow [How to run a test](README.md#how-to-run-a-test) and click **Map** once the zone has
loaded. Test 102.2 is in the game client: follow the steps in that test.

#### 102.2 A tall stair shows on every layer in the game

A human dungeon of 30 rooms with seven climbs: one spiral stair (room_8 down to room_5) and six stair towers, over
three map layers. Every one of those stairs climbs from one layer to the next. It is the same zone as
[90.2](#step-90-stair-maps). (This test used to look for two spirals and five
switchbacks. Master now builds one spiral here, and every other climb this tall as a stair tower.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

Then put it in the game, as in [step 84](#step-84-zone-row-and-doors):

1. In the side panel's **Export** row, leave the target at **arena** and press **Export to arena**.
2. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)). It copies the map files
   (`maps\arena*.txt`) into the client's `maps` folder, after moving the stock ones aside.
3. Restart the server, or type `#reload zone arena` in game, then `#zone arena`.
4. Open the map window (the **EQ** button, then **Map**).

- [ ] **[MUST]** Show the middle floor's layer. Do you see all seven stair labels: "Spiral_stair" once and
      "Stair_tower" six times?
- [ ] **[MUST]** Show the lowest floor's layer. Do you see five "Stair_tower" labels?
- [ ] **[MUST]** Show the highest floor's layer. Do you see two stair labels: "Spiral_stair" and one "Stair_tower"?
- [ ] **[MUST]** Walk down the spiral stair. Is its "Spiral_stair" label on the stair in the map window both at the
      top and at the bottom?
- [ ] **[SHOULD]** Are the "Entrance" and "Boss" labels and the walls still there, as before?

#### Known, not this step

- No zone in these tests has a stair that crosses three layers. The code labels one on all three (a test checks a
  made-up one), but you can't see it here.

<details>
<summary>Reference</summary>

Code: `generators/eqmap.stair_marks` is the one stair finder; each `StairMark` now carries the stair's foot and head
heights (`z_lo`, `z_hi`) and its flights and landings. `generators/mapview._stair_labels` draws the page's words from
it. `eqmap.stair_layers` lists every depth band holding some height in `[z_lo, z_hi]`, and `build_map_file` writes a
`P` label in each, 2 u (`LABEL_LIFT`) over the middle of the stair's part in that band (else one label at its mid
height in the Main_Band). A stair inside one band keeps its one label at its mid height, as in step 90.

Builds (`python main.py generate`, validated in one attempt at the link's seed), labels read back from the written map
files (world x, y, z):

| Test | Build | Bands (file: heights) | Stair labels written |
|---|---|---|---|
| 102.1 | dungeon, 12 rooms, seed 13 | `s102a.txt`: below 42.1; `_1`: 42.1 and up | 3 in each file: Stair_tower (corr_9, room_5 to room_6, 10 flights) at (-136.0, -91.9), z 16.3 and 67.8; Stair_tower (corr_1, room_5 to room_3, 8 flights) at (-121.1, -282.8), z 23.0 and 67.8; Water_column (corr_6, room_2 to room_1) at (22.8, -316.4), z 23.0 and 62.0 |
| 102.2 | dungeon, 30 rooms, seed 11 (re-read on master 2026-12-14) | main file: -32.2 to 43.6; `_1`: below -32.2; `_2`: 43.6 and up | main 7 (Spiral_stair, 6 Stair_tower); `_1` 5 Stair_tower (corr_3, corr_7, corr_10, corr_19, corr_28, each down to a floor at -68.1); `_2` 2: Spiral_stair (corr_6, room_8 at 87.9 to room_5 at 9.9) at (-29.6, 269.1), z 28.8 in the main file and 67.8 in `_2`, and Stair_tower (corr_11, room_11 at -1.3 to room_15 at 76.7) at (33.3, -274.5), z 23.2 and 62.2 |

Before this step the same builds wrote one label per stair: 3 and 7.

102.2 re-checked on master c26b8aec (2026-12-14), the build through the server (validated in one attempt): seed 11
now builds one spiral (the same as [38.2](../pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md)'s) and six stair towers, and
master builds no switchbacks. The labels per layer read back from the written map files and the map's **EQ export
view** (its `data-eq-layer` 0, 1 and 2) agree.

Tests: `tests/test_level_sidecar_maps.py::test_s102_one_finder_serves_both_maps` (the page's stairs and the file's are
`stair_marks`, at its points; with it emptied neither map draws one),
`::test_s102_a_tall_stair_is_labelled_on_every_layer` (0 to 150 over bands split at 50 and 100: labels at 27, 77 and
127; walls and room labels unchanged) and `::test_s90_each_stair_labelled_in_its_band_file` (two stacked builds, a
label per crossed band); `tests/test_eqmap.py::test_map_files_mirror_outline` and `::test_map_records_on_floor`.

</details>

### Step 90: Stair maps

[Step 90](../pillars/P-2-traversable/slices/S-90-stair-maps/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It fixes
[P-2-24](../pillars/P-2-traversable/OPEN.md#p-2-24) and [P-2-25](../pillars/P-2-traversable/OPEN.md#p-2-25), for
[S-90-Req-1](../pillars/P-2-traversable/slices/S-90-stair-maps/requirements.md#s-90-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-90-stair-maps/cards/03-look.md)).

#### What changed

Since [step 71](../pillars/P-2-traversable/slices/S-71-stair-records/archive.md) the page's map writes a small yellow
word on each stair that says what kind it is: "switchback", "spiral", "stair" or "water column". This step adds a row
for those words to the map's key, so you know what they are.

The map files the game reads (the map window in EverQuest) now name each stair too. Each stair gets a small blue-green
label: "Switchback", "Spiral_stair", "Stair" or "Water_column". Nothing else in those files changed.

#### How to test

Test 90.1 is on the page: follow [How to run a test](README.md#how-to-run-a-test) and click **Map** once the zone has
loaded. Test 90.2 is in the game client: follow the steps in that test.

#### 90.2 The game's map window names the stairs

A human dungeon of 30 rooms with seven climbs: one spiral stair (room_8 down to room_5) and six stair towers. It is
the same zone as [38.2](../pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md). (This test used to look for two spirals and five
switchbacks. Master now builds one spiral here, and every other climb this tall as a stair tower.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

Then put it in the game, as in [step 84](#step-84-zone-row-and-doors):

1. In the side panel's **Export** row, leave the target at **arena** and press **Export to arena**.
2. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)). It copies the map files
   (`maps\arena*.txt`) into the client's `maps` folder, after moving the stock ones aside.
3. Restart the server, or type `#reload zone arena` in game, then `#zone arena`.
4. Open the map window (the **EQ** button, then **Map**).

- [ ] **[MUST]** Do you see a small blue-green label on each of the seven stairs: "Spiral_stair" once and
      "Stair_tower" six times? (Each stair has a label on both layers it passes through, at the same spot, so with
      every layer showing the two sit on top of each other.)
- [ ] **[MUST]** Walk to the spiral stair. Is its "Spiral_stair" label on that stair in the map window?
- [ ] **[MUST]** Are the "Entrance" and "Boss" labels and the walls still there, as before?
- [ ] **[SHOULD]** Are the stair labels smaller than "Entrance" and "Boss", so they don't crowd the map?

#### Known, not this step

- The yellow words on the page's map and the labels in the game's files are worked out by two copies of the same
  rule ([archive follow-up](../pillars/P-2-traversable/slices/S-90-stair-maps/archive.md#follow-ups)). They agree
  today.
- A stair that climbs from one map layer to another is labelled on the layer that holds its middle height, so it may
  show on the upper or the lower floor's layer, not both.

<details>
<summary>Reference</summary>

Code: the key row is `generators/mapview._layered_legend` (`has_stairs`, layer `stairs`, swatch `#ffe082`). The map
files: `generators/eqmap.stair_marks` (one `StairMark` per corridor `builder.stair_shape` names, at the stairwell's
centre for a Switchback, spiral or water column, else the carry leg's middle, at the stair's mid height) and
`build_map_file`, which writes each as a `P` label, colour `STAIR_COLOUR` (0, 110, 140), size `STAIR_LABEL_SIZE` 1,
text `STAIR_TEXT`, lifted `LABEL_LIFT` 2 u, in the band holding its mid height (else the Main_Band).

Builds (`python main.py generate`, validated in one attempt at the link's seed):

| Test | Build | Stairs (corridor, rooms, shape) | Labels written |
|---|---|---|---|
| 90.1 | dungeon, 12 rooms, seed 13 (re-read on master 2026-12-14) | corr_1 room_5→room_3 stair tower (8 flights); corr_6 room_2→room_1 water column; corr_9 room_5→room_6 stair tower (10 flights) | `s90a.txt` and `s90a_1.txt` each: Stair_tower twice, Water_column (one label per stair on every layer it crosses, since [step 102](#step-102-stair-labels)) |
| 90.2 | dungeon, 30 rooms, seed 11 (re-read on master 2026-12-14) | corr_6 room_8→room_5 spiral (8 flights); stair towers corr_3 room_7→room_10 (6 flights), corr_7 room_1→room_2, corr_10 room_5→room_2, corr_11 room_11→room_15, corr_19 room_9→room_14, corr_28 room_3→room_6 (8 flights each) | 7 stairs, 14 stair labels over the three files: main 7 (Spiral_stair, Stair_tower 6), `_1` 5 Stair_tower, `_2` 2 (Spiral_stair, Stair_tower); see [102.2](#step-102-stair-labels) |

90.2 re-checked on master c26b8aec (2026-12-14), the build through the server (validated in one attempt): seed 11
now builds one spiral, the same as [38.2](../pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md)'s, and six stair towers, and
master builds no switchbacks. The labels read back from the written map files and the map's **EQ export view**.

Tests: `tests/test_level_sidecar_maps.py::test_s90_stairs_legend_row_and_map_file_labels` (the key row, one label per
stair, every other record unchanged) and `::test_s90_each_stair_labelled_in_its_band_file` (the written files of two
stacked builds); `tests/test_eqmap.py::test_map_files_mirror_outline_builds` and `::test_map_records_on_floor`
(stair labels on box builds); `tests/test_mapview_layers.py::test_eq_view_is_what_the_map_file_carries`.

</details>

### Step 84: Zone row and doors

[Step 84](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It checks
[P-3-4](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-4) and [P-3-11](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-11), for
[S-84-Req-1](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/requirements.md#s-84-req-1) and
[S-84-Req-2](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/requirements.md#s-84-req-2).

#### What changed

Nothing new in the game. Two earlier steps already did this work:
[step 47](#step-47-the-zone-row) gives an export the sky and fog of real zones of its kind, and
[step 55](#step-55-door-models) puts a real door from a matching classic zone in each locked
doorway. This step added tests for both. These two tests look at the kinds those steps did not:
an outdoor dungeon's sky and fog, and a fortress's doors.

#### How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Click the test's **Link to test** to build the zone, as in
   [How to run a test](README.md#how-to-run-a-test).
2. In the side panel's **Export** row, leave the target at **arena** and press
   **Export to arena**. The files land in the build's `export/arena/` folder.
3. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): move the
   stock files aside once, copy the new ones in, and apply `arena.sql` to the `peq` database.
   Keep the dump of the Arena's `zone` and `doors` rows from the first time: it is the undo.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`.

#### 84.1 An outdoor dungeon's sky and fog

An outdoor dungeon is a fort or ruin out in the open, like Crushbone or Mistmoore. It should be
outdoors, with a sky, but with a dark, dusky fog closer in than open land's.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=outdoor_dungeon&size=small&seed=84&generate=1)

- [ ] **[MUST]** Is there a sky overhead?
- [ ] **[MUST]** Is the fog dark and a little purple, like Mistmoore's, not pale grey like the
      Arena's?
- [ ] **[MUST]** Do the far walls of the fort fade into the fog, closer than open land would?
- [ ] **[SHOULD]** Try to summon a mount (a horse), which only works outdoors. Does it work?

#### 84.2 A fortress's doors

A fortress gets a single door from a classic fort. Each one should fill its locked doorway.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&locks=2&seed=84&generate=1)

Use the build's **Map** to find the doors: each one sits where a locked hall meets a room.

- [ ] **[MUST]** Do you see a door in each locked doorway (not an empty hole, and not floating
      in the room)?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap a
      player could squeeze through?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Does it look like a door you'd expect in a castle or keep?

#### Known, not this step

- Doors are about a fifth taller than their doorways for most themes. The extra part is hidden
  under the floor, so the door looks right from above it
  ([S-84 archive](../pillars/P-3-rof2-eqemu/slices/S-84-zone-row-doors/archive.md), decision 3).
- Keys are placeholders, so no player can open the doors yet ([S-17 Export](../pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md)).
- Which way a door swings was never checked in the client ([S-17 Export](../pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md)).

<details>
<summary>Reference</summary>

The zone row values come from `styles/zone_row.json` ([step 47](#step-47-the-zone-row)); the doors
from `rules/doors/catalogue.json` and `generators/doors.py` `pick` ([step 55](#step-55-door-models)).

| Test | What the SQL sets | Value |
|---|---|---|
| 84.1 | zone row, outdoor dungeon (8 stock zones: Crushbone, Mistmoore, Unrest, Karnor, ...) | `time_type` 5, `sky` 0, `castoutdoor` 1, clip 50-1350, fog 55, 25, 60 at 10-1150 |
| 84.2 | two doors, fortress, doorways 18 x 15 | `OBJ_KNDOOR102` (Karnor's Castle, Kurn's Tower), 1 leaf each, `size` 180, door height / doorway height 1.20 |

To see what the SQL set, in the `peq` database:

```sql
SELECT time_type, sky, castoutdoor, minclip, maxclip, fog_red, fog_green, fog_blue,
       fog_minclip, fog_maxclip FROM zone WHERE short_name='arena' AND version=0;
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size FROM doors
WHERE zone='arena' AND version=0 ORDER BY doorid;
```

</details>

### Step 79: Floor fingers

[Step 79](../pillars/P-2-traversable/slices/S-79-floor-fingers/tasks.md) is part of [P-2, Traversable](../pillars/P-2-traversable/PLAN.md).

#### What changed

Rough rooms (caves and other rooms with lumpy walls) could still keep a thin point of floor running into the wall,
too narrow for a player to walk into. [Step 39](../pillars/P-2-traversable/slices/S-39-walk-surface/tasks.md) took out most of them, but a few were left:
where the wall bent just before the point, or where the point ended in three short walls. Now the generator cuts
those points off too, with one straight cut each, so the wall meets the floor where a player can reach it.

The cut only takes floor no player could stand on. The rest of the room is the same as before.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test below has its own link.

#### 79.2 A short point in a cave room

A cave-themed dungeon of 16 rooms. Its room_4, near its north-west corner, had a short dead end a little narrower
than a player, with a flat end. Now its corners are cut, so a player standing in it touches the walls.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&room_count=16&verticality=moderate&seed=12&generate=1)

- [ ] **[MUST]** Use **Map** to find room_4. Walk into the little dead end near its north-west corner. Can you
      reach its end, with no thin crack of floor past you?
- [ ] **[MUST]** Can you still walk through every doorway of room_4?

#### Known, not this step

- **Only the room outline changed.** The doorway strips and the middle of each room are never cut.
- **Nothing here has been looked at in the 3D viewer yet.**

<details>
<summary>Reference</summary>

<details>
<summary>Measurements and build details</summary>

Measured on rough (voronoi) rooms only, plan only, seeds 1 to 20: dungeon 16 rooms (159 rough rooms), cave theme
16 rooms (276), outdoor dungeon 8 rooms (143), all moderate. A finger is floor outside the floor's opening by a
2 u disc (a body, `LINK_MIN` across), touching the opening in one place (a dead end), at least 4 u long
(its longest span), on a 0.25 u grid.

| Case | Room | Finger before (long, u²) | After |
|---|---|---|---|
| 79.1 dungeon seed 5 | room_4 at (280, 48) | 7.8 u, 17.6 u² | none |
| 79.2 cave seed 12 | room_4 at (-150, -163) | 4.3 u, 4.8 u² | none |
| 79.3 cave seed 18 | room_12 at (44, 68) | 5.8 u, 6.2 u² | none |
| cave seed 4 | room_5 at (307, -30) | 4.0 u, 3.3 u² | none |
| cave seed 11 | room_11 at (-645, 183) | 4.3 u, 6.9 u² | none |

Fingers over the three zone kinds: 5 before, 0 after. 15 of 578 rough rooms change; the most walkable floor any
room loses is 4.1 u² (0.05%). The cut is `generators/outline.py` `_shave_fingers` (step 79 task 1).

</details>

</details>

### Step 55: Door models

[Step 55](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It fixes
[P-3-11](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-11), for
[S-55-Req-1](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/requirements.md#s-55-req-1).

#### What changed

A locked door in an export used to be the same plain wooden door every time, whatever the
dungeon. Now each door is a real door from a classic zone that matches the dungeon's theme: a
tomb gets Unrest's door, a sunken ruin a sea door, a city a pair of tall castle doors. The door
is sized to fill its doorway from one side to the other and from the floor to the top. Some
doors come as a pair that meet in the middle.

#### How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Click the test's **Link to test** to build the zone, as in
   [How to run a test](README.md#how-to-run-a-test). Each one is a dungeon with two locked doors.
2. In the side panel's **Export** row, leave the target at **arena** and press
   **Export to arena**. The files land in the build's `export/arena/` folder.
3. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): move the
   stock files aside once, copy the new ones in, and apply `arena.sql` to the `peq` database.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`. Use the build's **Map** to find the doors: each one sits where a
   locked hall meets a room.

Look at each door from both sides, then try to walk through it. You have no key, so it should
stay shut. To see it swing, type `#gm on` and click it: a GM may open a locked door. Type
`#gm off` after.

#### 55.1 A tomb's door

A tomb gets a single door from Unrest. It should fill its doorway: no gap at either side, and
its top level with the top of the doorway.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=tomb&locks=2&seed=55&generate=1)

- [ ] **[MUST]** Do you see a door in each locked doorway (not an empty hole, and not floating
      in the room)?
- [ ] **[MUST]** Does each door reach from one side of the doorway to the other, with no gap a
      player could squeeze through?
- [ ] **[MUST]** Is the top of the door level with the top of the doorway, with no gap above it
      and no part sticking up into the wall?
- [ ] **[MUST]** Does the door stay shut when you walk into it?
- [ ] **[SHOULD]** Does it look like a door you'd expect in a tomb or crypt?

#### 55.2 A city's pair of doors

A city gets a pair of tall doors from Katta Castellum that meet in the middle.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=war_city&locks=2&seed=55&generate=1)

- [ ] **[MUST]** Are there two doors in each locked doorway, one hanging from each side?
- [ ] **[MUST]** Do the two meet in the middle, with no gap between them?
- [ ] **[MUST]** Do they stand flat in the same line, not one in front of the other?
- [ ] **[MUST]** Is their top level with the top of the doorway?
- [ ] **[SHOULD]** With `#gm on`, click each one. Does each swing on its own side's hinge,
      without passing through the other or the wall?

#### 55.3 A sunken ruin's sea door

A sunken ruin gets a door from the Abysmal Sea. This model is stored turned sideways, so this
test checks it gets turned back to fit the doorway.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=sunken_ruin&locks=2&seed=55&generate=1)

- [ ] **[MUST]** Does the door stand across the doorway (not along the hall, end-on to you)?
- [ ] **[MUST]** Does it fill the doorway side to side and floor to top?
- [ ] **[SHOULD]** With `#gm on`, click it. Does it swing open on its hinge?

#### Known, not this step

- Keys are placeholders: each door's key item is a made-up number the SQL's header names, so no
  player can open them yet ([S-17 Export](../pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md)).
- The doors open one at a time: a pair isn't linked, so opening one leaf leaves the other shut.
- Which way a door swings was never checked in the client
  ([S-17 Export](../pillars/P-3-rof2-eqemu/slices/S-17-export/tasks.md)).

<details>
<summary>Reference</summary>

The door models are the stock door catalogue, `rules/doors/catalogue.json`, made by
`scripts/door_survey.py` from the local server's `peq` database (its `doors` rows) and the client
files ([step 55 task 1](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/cards/01-catalogue.md)).
Which door a doorway takes is `generators/doors.py` `pick` ([task 2](../pillars/P-3-rof2-eqemu/slices/S-55-door-models/cards/02-snap.md)):
of the theme's doors, the one whose height comes closest to the doorway's once it spans the
doorway's width (one leaf or two). The door's top meets the doorway's top; what is taller goes
below the floor, at most a quarter of the door.

| Test | Theme | Doorway (w x h) | Model | Leaves | `size` | Door height / doorway height |
|---|---|---|---|---|---|---|
| 55.1 | tomb | 18 x 15 | `OBJ_UNDOOR2` (Unrest) | 1 | 151 | 1.20 |
| 55.2 | war_city | 18 x 15 | `OBJ_KATDOOR303A` (Katta Castellum) | 2 | 28 | 1.06 |
| 55.3 | sunken_ruin | 18 x 15 | `OBJ_SCADOOR801` (Abysmal Sea; stored turned a quarter) | 1 | 129 | 1.03 |

To see the rows the SQL wrote, in the `peq` database:

```sql
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size, opentype, keyitem
FROM doors WHERE zone='arena' AND version=0 ORDER BY doorid;
```

</details>

### Step 47: The zone row

[Step 47](../pillars/P-3-rof2-eqemu/slices/S-47-zone-row/tasks.md) is part of
[P-3, Usable in RoF2 and EQEmu](../pillars/P-3-rof2-eqemu/PLAN.md). It fixes
[P-3-4](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-4).

#### What changed

An export takes over a real zone, like the Arena. Before this step, the zone kept the Arena's
outdoor sky, light and fog, even when the build was a dungeon. Now the export's SQL also sets
the zone's kind (indoor or outdoor), sky, fog and view distance. It copies them from real
zones of the same kind: a dungeon gets a dungeon's dark, close fog, and outdoor land gets an
open sky with pale, far fog.

#### How to test

These tests are in the game client, on the local EQEmu server. Follow
[Testing an export on a local EQEmu server](../GUIDE.md) to set it up (the server, the test
client and a GM account). Then, for each test:

1. Click the test's **Link to test** to build the zone, as in
   [How to run a test](README.md#how-to-run-a-test).
2. In the side panel's **Export** row, leave the target at **arena** and press
   **Export to arena**. The files land in the build's `export/arena/` folder.
3. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)): move the
   stock files aside once, copy the new ones in, and apply `arena.sql` to the `peq` database.
   Keep the dump of the Arena's `zone` row from the first time: it is the undo.
4. Restart the server, or type `#reload zone arena` in game.
5. In game, type `#zone arena`.

Look up and far ahead. If you can't tell, compare with a real zone of that kind: Befallen for a
dungeon, the Karanas for outdoor land.

#### 47.1 A dungeon feels like a dungeon

A dungeon exported over the Arena should look indoors: dark, brownish fog that closes in, and
no day or night sky changes. Before this step it kept the Arena's grey outdoor fog.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&seed=47&generate=1)

- [ ] **[MUST]** Does the fog look dark and brownish, like Befallen's or Guk's, not grey or
      sky-coloured?
- [ ] **[MUST]** Does the far end of a long room or hall fade into the fog, closer than in the
      Arena before?
- [ ] **[SHOULD]** If you can see out anywhere (the way in, a gap overhead), is there **no**
      blue sky or clouds?
- [ ] **[SHOULD]** Try to summon a mount (a horse), which only works outdoors. Does the game
      say you can't do that here?

#### 47.2 Outdoor land feels outdoors

Wilderness exported over the Arena should look outdoors: an open sky, and pale fog that sits
far away.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=wilderness&size=small&seed=47&generate=1)

- [ ] **[MUST]** Is there a sky overhead, with clouds?
- [ ] **[MUST]** Is the fog pale (white or light grey) and far off, so you can see across the
      land?
- [ ] **[SHOULD]** Can you summon a mount here?

#### Known, not this step

- Only the sky, fog, view distance and the indoor/outdoor flags change. Rain and snow chances,
  the zone's names and its rules stay the Arena's.
- NPCs have no line of sight or pathing in a Takeover: the server has no map for it
  ([P-3-6](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)).

<details>
<summary>Reference</summary>

The values come from `styles/zone_row.json`, made by `scripts/zone_row_survey.py` from the
local server's `peq` database ([step 47 task 1](../pillars/P-3-rof2-eqemu/slices/S-47-zone-row/cards/01-measure.md)).
Per zone type: flags are the most common value among its stock zones, distances and colours
the median.

| Zone type | Stock zones | `time_type` | `sky` | `castoutdoor` | clip (near-far) | fog colour | fog (near-far) |
|---|---|---|---|---|---|---|---|
| dungeon | 23 (Befallen, Guk, Sebilis, Paw, ...) | 0 indoor dungeon | 0 | 0 | 50-1040 | 50, 40, 25 | 10-1040 |
| city | 17 (Neriak, Kaladim, Qeynos, Halas, ...) | 2 outdoor city | 0 | 1 | 50-1200 | 100, 120, 80 | 10-1200 |
| wilderness | 74 (the Karanas, Commonlands, ...) | 1 outdoor | 1 | 1 | 50-1700 | 200, 200, 200 | 80-1650 |
| outdoor dungeon | 8 (Crushbone, Mistmoore, Unrest, ...) | 5 outdoor dungeon | 0 | 1 | 50-1350 | 55, 25, 60 | 10-1150 |

`ztype` is 255 in every group, as stock has it. The Arena's own row before an export:
`time_type` 2, `sky` 1, clip 50-1800, fog 100, 100, 100 at 10-1800.

To see what the SQL set, in the `peq` database:

```sql
SELECT time_type, sky, castoutdoor, minclip, maxclip, fog_red, fog_green, fog_blue,
       fog_minclip, fog_maxclip FROM zone WHERE short_name='arena' AND version=0;
```

</details>

## Questions for you

Decisions only you can make. No zone to look at.

### Step 372: Rule features

[Step 372](../pillars/P-7-engaging/slices/S-372-rule-features/tasks.md) is a plan for moving room
types and room features out of code and into rule files, so a rule can say "this room is a
temple", and a lava dungeon's big open room can roll for a crack or a lava floor with a bridge.
Questions 2 to 6 are answered
([step 372 decision 4](../pillars/P-7-engaging/slices/S-372-rule-features/archive.md#decisions)).
One question is left ([task 3](../pillars/P-7-engaging/slices/S-372-rule-features/cards/03-look.md)).
Nothing is built until it is answered ([P-7-162](../pillars/P-7-engaging/OPEN.md#p-7-162)).

#### 372.1 Who decides what

What it's for: the plan puts each choice in one of two places.

- **The map rules** pick how the rooms join and what each room is: a forge, a storeroom, a
  throne room.
- **Each kind of room's own list** picks what is built inside that kind of room: a lava pool, a
  crack, a dais, pillars.

So a forge is a forge because the map rules said so, and it has a lava pool because the forge's
own list rolled one. Decor (the small props) still comes last, after both.

- Read: [In short](../pillars/P-7-engaging/slices/S-372-rule-features/design.md#in-short)
- [ ] [MUST] Is this the way you want the choices split? (yes, or what should decide what)

<details>
<summary>Reference</summary>

- Survey: `python scripts/rule_feature_survey.py --seeds 1-40`, output in
  `F:\Dev Projects\eq_s3d-scratch\s372\`. 480 zones, 12 themes, 16 rooms each.
- Open rooms (short side at least 12 H): 34 % (cave) to 41 % (warren).
- Forge rooms: lava pool 73 %, channel 26 %, cracks 27 %, lavafall 39 %, island 2 %.
- A bridge over lava today: 2 % of a lava forge's rooms.

</details>

### Step 347: Design review

[Step 347](../pillars/P-9-engineering/slices/S-347-design-review/tasks.md) is part of
[P-9, Engineering](../pillars/P-9-engineering/PLAN.md), for
[S-347-Req-1](../pillars/P-9-engineering/slices/S-347-design-review/requirements.md#s-347-req-1) and
[S-347-Req-2](../pillars/P-9-engineering/slices/S-347-design-review/requirements.md#s-347-req-2). It comes from
your ask on 2026-12-07: "take a pass at reviewing the design and generation we currently have implemented and
decide if there are any improvements we could make or modularizations to ensure long term success". Waiting
on your choice ([task 3](../pillars/P-9-engineering/slices/S-347-design-review/cards/03-look.md)).

#### What changed

Nothing in the generator changed. We measured the code and wrote down what we found in the
[review](../pillars/P-9-engineering/slices/S-347-design-review/design.md): which files are too big, which files
every step has to touch, where merges clash, and where the docs say something the code doesn't do. Then we
wrote ten ideas to fix it, best first. This page is where you pick which ideas become steps.

The short story: three files (the room layout, the mesh builder and the walk check) hold almost a quarter of
the code, and most steps need one of them, so steps wait in line for each other. Merges almost never clash in
code; they clash in two shared lists (this folder's index and the build fingerprints in one test).

#### How to test

There is no zone to build. Open the
[review](../pillars/P-9-engineering/slices/S-347-design-review/design.md), read "Proposals, ranked", and answer
each check below. A "yes" opens a step for that idea; a "no" drops it; "later" keeps it on the open list.

#### 347.1 Stop the clashes in shared lists

Two shared lists cause 62 of the 67 merges that clashed. A one-line git setting and one small file per build
fingerprint would let them merge by themselves. No zone changes.

- Open [proposal 1](../pillars/P-9-engineering/slices/S-347-design-review/design.md#1-stop-the-append-only-conflicts-s-1-step-no-risk-to-builds).

- [ ] **[SHOULD]** Make this a step?

#### 347.2 Split the three big files

Cut the walk check, then the mesh builder, then the room layout into smaller files by topic, so two steps
can work on stairs and on Districts at the same time. Each cut moves code without changing it: every saved
build fingerprint must stay the same, which proves no zone changed.

- Open proposals [2](../pillars/P-9-engineering/slices/S-347-design-review/design.md#2-analyzertraversepy-into-a-package-m-2-steps-low-risk),
  [3](../pillars/P-9-engineering/slices/S-347-design-review/design.md#3-generatorsgeometrypy-into-a-package-ml-3-steps-lowmedium-risk) and
  [4](../pillars/P-9-engineering/slices/S-347-design-review/design.md#4-layoutgenerator-into-mixins-then-into-functions-l-4-steps-medium-risk).

- [ ] **[SHOULD]** Split the walk check (proposal 2)?
- [ ] **[SHOULD]** Split the mesh builder (proposal 3)?
- [ ] **[SHOULD]** Split the room layout (proposal 4)?

#### 347.3 One list for every control

Adding one control (the hidden walls) meant editing 12 files. One list of controls would feed the planner,
the server, the command line and the page.

- Open [proposal 5](../pillars/P-9-engineering/slices/S-347-design-review/design.md#5-one-table-for-controls-m-3-steps-low-risk-to-builds).

- [ ] **[SHOULD]** Make this a step?

#### 347.4 One place for each kind of thing

A new kind of placed model (like ladders) or room feature (like a dais) is spread over 5 to 9 files. A list
for each would keep a new kind in one file.

- Open [proposal 6](../pillars/P-9-engineering/slices/S-347-design-review/design.md#6-placed-layers-and-feature-kinds-behind-registries-m-23-steps-medium-risk).

- [ ] **[SHOULD]** Make this a step?

#### 347.5 Tidy who imports whom, and name the build's stages

Proposal 7 stops the generator reaching back into the planner and the walk check reaching into the mesh
builder. Proposal 8 turns the build into a list of named stages; it is the biggest and riskiest idea, best
done last.

- Open proposals [7](../pillars/P-9-engineering/slices/S-347-design-review/design.md#7-untangle-the-layers-s-12-steps-low-risk)
  and [8](../pillars/P-9-engineering/slices/S-347-design-review/design.md#8-name-the-stages-in-the-build-l-3-steps-mediumhigh-risk).

- [ ] **[SHOULD]** Untangle the imports (proposal 7)?
- [ ] **[SHOULD]** Name the build's stages (proposal 8)?

#### 347.6 Fix the docs, and cut test time

The docs say a few things the code no longer does (ladders "not built yet", zone lines "not built yet", old
file sizes). Proposal 10 lists what the quick tests spend their time on and what could be cut.

- Open proposals [9](../pillars/P-9-engineering/slices/S-347-design-review/design.md#9-docs-catch-up-s-1-step-in-the-close-or-a-docs-step)
  and [10](../pillars/P-9-engineering/slices/S-347-design-review/design.md#10-test-cost), and the table
  [Where the docs and the code disagree](../pillars/P-9-engineering/slices/S-347-design-review/design.md#where-the-docs-and-the-code-disagree).

- [ ] **[MUST]** Fix the docs in the close (proposal 9)?
- [ ] **[SHOULD]** Make the test cuts a step (proposal 10)?

#### Known, not this step

- The order the review suggests (1, then 7 and 2, then 3, then 4; 5 and 6 beside them; 8 last) is a
  suggestion; you can pick any.

<details>
<summary>Reference</summary>

| Measure | Value |
|---|---|
| Code | 90,323 lines in 117 modules |
| Biggest files | `generators/layout.py` 7,917; `generators/geometry.py` 7,002; `analyzer/traverse.py` 5,925 |
| Steps that touched them | 76, 53 and 47 slices |
| Merges that clashed | 67 of 683: 52 on `docs/acceptance/README.md`, 10 on `tests/test_layout_engine.py`, 2 in code |
| Import cycle | 54 modules, counting imports inside functions |
| Measured by | `python scripts/design_metrics.py` at master `97848baf` |

</details>

### Retire the looks a test proves

These looks check a fact that a test already proves, or that a test should prove. A fact gets a
test, not a look ([`AGENTS.md`](../../AGENTS.md), "Validation never blocks other work"). Say yes
(or name the rows to keep) and the lead ticks each look as retired. Rows marked "needs a test"
get a test first.

| Look | What it asked | The test that proves it |
|---|---|---|
| [412.1, 412.2](../pillars/P-5-look-and-feel/slices/S-412-tile-rounding/tasks.md) | Small rooms small again; floors whole tiles | [`test_covered_floors`](../../tests/test_covered_floors.py) `::test_a_room_rounds_toward_its_race_size_mix`, `::test_a_built_room_is_whole_tiles_across` |
| [413.2](../pillars/P-5-look-and-feel/slices/S-413-hub-corridors/tasks.md) (413.1 and 413.3 passed) | room_8 to room_9 joined, each with its own doors | [`test_corridor_clearance`](../../tests/test_corridor_clearance.py) `::test_raced_clash_moves_a_door_instead_of_dropping_the_link`, the walk gate |
| [422.1, 422.2](../pillars/P-5-look-and-feel/slices/S-422-conflict-drops/tasks.md) | A link that was dropped is kept | [`test_corridor_clearance`](../../tests/test_corridor_clearance.py), its two new cases |
| [407.1, 407.2](../pillars/P-5-look-and-feel/slices/S-407-dais-size/tasks.md) | A dais a quarter of its room, by a wall, walkable | [`test_room_placement`](../../tests/test_room_placement.py) `::test_a_dais_takes_the_side_furthest_from_the_doors_that_fits`, `::test_a_shaped_rooms_dais_keeps_its_share_against_its_own_wall`; [`test_gate_features`](../../tests/test_gate_features.py) `::test_a_dais_with_no_way_up_fails`. Its SHOULD (no strip narrower than the player by a curved wall): needs a test |
| [406.2](#step-406-door-width-and-ceiling) | A goblin doorway one and a half halls wide | [`test_door_width_ceiling`](../../tests/test_door_width_ceiling.py) `::test_a_raced_door_is_its_race_width_and_its_mouth_meets_it` (the hole at its roof is [P-5-378](../pillars/P-5-look-and-feel/OPEN.md#p-5-378)) |
| [404.2](#step-404-hewn-raised-floor) | A dais on the raised floor with no gap | [`test_feature_mesh`](../../tests/test_feature_mesh.py) `::test_room_checks_pass_with_features_standing_in_it`, [`test_relief`](../../tests/test_relief.py) `::test_built_mesh_has_the_relief_and_is_closed_and_walkable` |
| [401.2](#step-401-size-mix-and-door-places) | Goblin doors off their walls' middles | [`test_size_mix_doors`](../../tests/test_size_mix_doors.py) `::test_raced_doors_leave_the_middle_within_the_corner_margin` |
| [399.1 to 399.4](../pillars/P-5-look-and-feel/slices/S-399-contract-fixes/tasks.md) | 45-degree corner cuts, no lip beside a door | [`test_outline_contract`](../../tests/test_outline_contract.py) `::test_every_shape_holds_the_contract`, `::test_a_pinned_failure` |
| [378.2, 378.3](#step-378-district-fill) | District fill on a smaller map; none with no Districts | [`test_mapview_layers`](../../tests/test_mapview_layers.py) sweep, `::test_a_zone_without_districts_has_no_district_fill_or_halo` |
| [375.1, 375.2](../pillars/P-4-true-layout/slices/S-375-map-key/tasks.md) | The map key covers nothing and names Districts by colour | [`test_mapview_layers`](../../tests/test_mapview_layers.py) `::test_the_key_covers_no_room_corridor_or_label`, `::test_the_key_names_each_district_beside_its_colour` |
| [371.1, 371.2](../pillars/P-7-engaging/slices/S-371-basin-symmetry/tasks.md) | A built basin on its room's centre line | [`test_floor_pools`](../../tests/test_floor_pools.py) `::test_a_built_basin_sits_square_in_its_room`, `::test_each_form_lies_as_designed` |
| [98.1 to 98.3](../pillars/P-1-web-app/slices/S-98-page-tidy/tasks.md) | Topology line under a hill; District names plain | [`test_web_panel`](../../tests/test_web_panel.py) `::test_the_readout_names_the_topology`, `::test_the_readout_names_districts_as_the_map_does`; [`test_planner`](../../tests/test_planner.py) |
| [93.1 to 93.5](../pillars/P-6-iterative-feedback/slices/S-93-outdoor-edits/tasks.md) | Room edits on an outdoor dungeon's hill | [`test_edits_outdoor`](../../tests/test_edits_outdoor.py) |
| [89.1, 89.2](../pillars/P-1-web-app/slices/S-89-planner-followups/tasks.md) | Topology words, the plan readout, labels | [`test_web_panel`](../../tests/test_web_panel.py), [`test_planner`](../../tests/test_planner.py) `::test_a_linear_crypt_is_linear` |
| [63.1 to 63.4](../pillars/P-1-web-app/slices/S-63-page-fixes/tasks.md) | Tooltips, script-set values, WASD on focus, the rule set | [`test_web_panel`](../../tests/test_web_panel.py) `::test_every_control_has_a_tooltip`, `::test_a_value_set_by_script_shows_at_once`, `::test_wasd_with_a_control_focused_never_moves_the_camera` |
| [62.2](#step-62-district-looks) | Each cave District's grotto boss | [`test_district_boss`](../../tests/test_district_boss.py) `::test_every_cave_district_has_its_grotto_boss` |
| [60.1, 60.2](../pillars/P-7-engaging/slices/S-60-site-weights/tasks.md) | Site kinds in stock's shares; a farm by an outdoor dungeon | [`test_site_placement`](../../tests/test_site_placement.py) `::test_site_kinds_come_out_in_stock_shares`; [`test_site_builds`](../../tests/test_site_builds.py) |
| [59.1, 59.2](../pillars/P-5-look-and-feel/slices/S-59-room-view/tasks.md) | Sites in the room list; a reroll drops a blocking Prop | [`test_roomview_list`](../../tests/test_roomview_list.py); [`test_room_tools`](../../tests/test_room_tools.py) `::test_a_reroll_drops_a_prop_that_cuts_floor` |
| [57.1 to 57.5](../pillars/P-5-look-and-feel/slices/S-57-room-tools/tasks.md) | The room view matches the build; stand-ins; the side view | [`test_room_tools`](../../tests/test_room_tools.py), [`test_topology_rules_script`](../../tests/test_topology_rules_script.py), [`test_inspect_views`](../../tests/test_inspect_views.py) |
| [54.2](#step-54-district-purposes) | The sidecar names each room's District | [`test_district_layout`](../../tests/test_district_layout.py) `::test_layout_record_names_each_rooms_district` |
| [53.3](#step-53-wilderness-sites) | More places at Dense | [`test_site_placement`](../../tests/test_site_placement.py) `::test_dense_places_at_least_normal_of_each_purpose` |
| [48.1 to 48.3](../pillars/P-1-web-app/slices/S-48-names/tasks.md) | District names plain; labels apart; a race's home | [`test_mapview_layers`](../../tests/test_mapview_layers.py), [`test_server`](../../tests/test_server.py), [`test_planner`](../../tests/test_planner.py) |
| [45.1 to 45.3](../pillars/P-4-true-layout/slices/S-45-map-labels/tasks.md) | Map labels; a District's colour on its own rooms | [`test_mapview_layers`](../../tests/test_mapview_layers.py) `::test_a_district_region_covers_only_its_own_rooms`, `::test_a_failed_trace_keeps_the_layers_and_says_so` |
| [43.1 to 43.3](../pillars/P-5-look-and-feel/slices/S-43-feature-tops/tasks.md) | Feature tops solid and textured from above | [`test_geometry_feature_tops`](../../tests/test_geometry_feature_tops.py) |
| [42.2, 42.4, 42.5](#step-42-entrance-gap) | The entrance gap walks | [`test_entrance_gap_survey`](../../tests/test_entrance_gap_survey.py), the walk gate |
| [39.1 to 39.4](../pillars/P-2-traversable/slices/S-39-walk-surface/tasks.md) | No wall in a doorway, no floor cracks, a cut Prop warned | The walk gate; [`test_decor_cut_drop`](../../tests/test_decor_cut_drop.py); [`test_web_warnings`](../../tests/test_web_warnings.py). Floor fingers ([P-2-15](../pillars/P-2-traversable/OPEN.md#p-2-15), [P-2-19](../pillars/P-2-traversable/OPEN.md#p-2-19)): needs a test |
| [44.1 to 44.3](../pillars/P-1-web-app/slices/S-44-web-polish/tasks.md) | The Decor tooltip, script values, WASD on focus | [`test_web_panel`](../../tests/test_web_panel.py). The address bar after a script sets controls: needs a test |
| [P-1-20](../pillars/P-1-web-app/OPEN.md#p-1-20) | The page's Decor list starts on None | [`test_decor_controls`](../../tests/test_decor_controls.py) `::test_cli_unchosen_decor_builds_none` covers the command line only. The page: needs a test |
| [P-5-34](../pillars/P-5-look-and-feel/OPEN.md#p-5-34), [P-6-4](../pillars/P-6-iterative-feedback/OPEN.md#p-6-4) | Old looks never taken: dais and point-of-interest places; resize and edit words | [`test_room_placement`](../../tests/test_room_placement.py); [`test_resize`](../../tests/test_resize.py), [`test_edit_interpreter`](../../tests/test_edit_interpreter.py) |
| [P-7-34](../pillars/P-7-engaging/OPEN.md#p-7-34) | The page shows the quality gate's warnings | [`test_web_warnings`](../../tests/test_web_warnings.py) covers the wording only. The banner: needs a test |
