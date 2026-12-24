# Looks waiting on you

The one running list of looks: every look still waiting on you, and nothing else. A look is here
only for how something reads (shape, texture, light, does it look hand-made) or for a question no
test can answer (the RoF2 client, a design choice). A fact a test can prove gets a test instead.

This list is pruned all the time. A look leaves once it passes, or once later work replaces or
supersedes it: a later step that redoes the same thing, or a failure that became an open item or
a fix with its own look. The looks that left are in git history. How a look is written, and how
to run one, is in the [README](README.md#how-to-write-a-look).

Highest value first: graph layout, then rooms, then surfaces, then decor. Each test keeps its
number (427.4 is step 427's fourth test). Answer each check with yes or no.

## Contents

- [Rooms](#rooms)
  - [Step 427: Sunken aisle and bare dais rooms](#step-427-sunken-aisle-and-bare-dais-rooms): 427.1, 427.3
  - [Step 426: Dais rooms read important](#step-426-dais-rooms-read-important): 426.2
- [Surfaces and light](#surfaces-and-light)
  - [Step 483: A painted zone on the site](#step-483-a-painted-zone-on-the-site): 483.1
  - [Tomb ceiling: long roof slabs](#tomb-ceiling-long-roof-slabs): TC.1
  - [Step 487: An ossuary's bone walls, shelves and cornice](#step-487-an-ossuarys-bone-walls-shelves-and-cornice): 487.1, 487.2, 487.3

## Rooms

Each room's shape, roof, floor and doorways.

### Step 427: Sunken aisle and bare dais rooms

[Step 427](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-427-Req-1](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-1) and
[S-427-Req-2](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-2)
([P-5-340](../pillars/P-5-look-and-feel/OPEN.md#p-5-340),
[P-5-352](../pillars/P-5-look-and-feel/OPEN.md#p-5-352)). Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/04-look.md)).

**Hold off on 427.1 for now:** in the [23 December run](RESULTS-2026-12-23.md) one raised side stopped short of the wall and
stood in two heights.
[Task 6](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/06-aisle-sides-reach.md)
fixes that and re-points the seed. 427.2 passed. 427.3's walkway passed in the browser on
2026-12-23; only its throne, on the local server, is left.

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

#### 427.1 A sarnak throne room with a sunken aisle (seed 13)

Go to **room_11**, the throne room. Its walkway runs west to east through the middle, from its
one door in the west wall; the floor along the south and the north walls is raised, with steps
down to the walkway.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=13&generate=1&focus=room_11)

- [ ] **[MUST]** Does the middle walkway read as a sunken road through the room, lower than its sides?
- [ ] **[MUST]** Do both raised sides meet the walls cleanly, with no gap and nothing poking through?
- [ ] **[MUST]** Can you walk up the steps onto each raised side, and back down?

#### 427.3 An ogre throne room's aisle leads to the throne (seed 12)

Go to **room_11**, the ogres' throne room. Its walkway runs east to west, from its one door in
the east wall, with raised floor on the north and south sides (the south side a narrow ledge,
about half again as high as the north) and the throne standing on the walkway's floor at its west end.
The throne is a stock model, which the GitHub Pages site can't show; look at it on the local
server ([the same link there](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&seed=12&generate=1&focus=room_11)).

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&seed=12&generate=1&focus=room_11)

- [x] **[MUST]** Does the walkway read as the way through the room, with the sides raised above it? (Yes, 2026-12-23.)
- [ ] **[SHOULD]** On the local server, does the throne on the walkway look like a fair place for it?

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
- Re-checked on master `b1a55bb2` (2026-12-17, each link built through the server's generate,
  validated in one attempt): sarnak 13 room_11, a throne room 152 x 234 u, sides on the west
  (x -291 to -257) and the east (x -174 to -139), both 7.7 u high; sarnak 17 room_11, a
  barracks 152 x 190 u, the south side 22 u deep and the north side 86 u deep, both 7.7 u
  high, two pillars in the walkway; ogre 12 room_11, a throne room 234 x 152 u, the west side
  14.3 u high and the east side 7.7 u, the throne's plinth on the walkway.
- Re-read on master `5fc2030a` after step 455's fortress grammar (the sarnak's home theme), with
  `plan_to_spec(ZonePlan.from_controls(...))` at each link's settings (spec only, no mesh); an
  aisle is a room's two daises with their steps facing each other. Sarnak 13 room_11: still a
  throne room 152.3 x 234 x 90 u, one door (north), sides on the west (x 624 to 657) and the
  east (x 742 to 776), both 7.65 u high. Sarnak 17: no barracks with an aisle; over seeds 17 to
  23 the first is seed 23, room_9, a barracks 152.3 x 152.3 x 75.2 u, doors north and south,
  sides on the west (x 768 to 803, 35 u deep) and the east (x 889 to 921, 32 u deep), both
  7.65 u high, no pillars. Ogre 12 is a warren, not a fortress, so step 455 left it alone.
- 427.3 re-read on master `a42d14eb` (2026-12-22) the same way, after step 459 laid the warrens
  out again (the link builds and passes the walk check in one attempt). Ogre 12 room_11: still
  the throne room, 152.3 x 234 x 90 u, one door (east, corr_9 from room_9). The north side
  (x -214 to -62, y 581 to 689) is 9.07 u high with its steps on the south; the south side
  (x -188 to -89, y 455 to 473, 18.6 u deep) is 13.49 u high with its steps on the north. The
  boss point is on the walkway at its west end, and one pillar stands on the walkway.
- 427.1 and 427.2 re-read at S-455 task 10 (the fortress walked round: a hall between the wings'
  roots, the throne up a stair hall), with `plan_to_spec` at each link's settings; an aisle is
  two daises with their steps facing each other. Sarnak 13 room_11: still the throne room with
  an aisle, 234 x 228.5 x 90 u, one door (west, corr_6 from room_10); the south side x 530 to
  725, y -116 to -49, 7.65 u high, steps on the north; the north side two pieces, x 530 to 627
  (4.5 u) and 627 to 676 (7.65 u), y 45 to 113, steps on the south. Sarnak 23 has no barracks
  with an aisle any more; seeds 24-26 none either; seed 27 is the first: room_8, a barracks 229
  x 190 x 75.2 u, doors south and west; the south side two pieces (x 296 to 377 and 444 to 525,
  y 189 to 241) and the north side (x 296 to 525, y 326 to 379), all 7.65 u high. Both links
  build and pass the walk check in one attempt.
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

**Hold off for now:** in the [23 December run](RESULTS-2026-12-23.md) seed 1's throne room had an ordinary dais and no stage.
[Task 5](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/05-stage-back.md) brings the
stage back and re-points the seed.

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

#### 426.2 A sarnak throne room's stage: the throne (seed 3)

The stage passed on 2026-12-17. Left: the throne on it. The throne room is now **room_11** in
seed 3: step 455 and its task 10 laid the fortresses out again (a sarnak with no theme builds a
fortress), and seed 1's throne room has no stage any more. The stage runs along the room's east end, with its steps down on its west front, and the throne stands on
it, with a brazier on each side. The throne is a stock model, which the GitHub Pages site can't
show, so this link is the local server's. It asks for Decor normal: with no Decor (the page's
default) no throne is placed.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&decor=normal&seed=3&generate=1&focus=room_11)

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
- Re-read on master `5fc2030a` after step 455's fortress grammar: the spec with
  `plan_to_spec(ZonePlan.from_controls(...))` (the stage is what `room_layouts._stage`
  returned), the Props with `scripts/stage.py` world, attach, rooms and decor at Decor normal.
  Sarnak 1 room_11: the throne room, 152.3 x 234 x 90 u, one door (north); the stage along the
  east end, x 803 to 836 (33 u deep) by y -536 to -319, 9.3 u high, its steps on its west front;
  the boss spot on it. Its Props: `NTHRONE` at (807.6, -429.6), on the stage, and two
  `KURBRAZIER101` beside it. Still seed 1, so no search was needed.
- Re-pointed at S-455 task 10 with `plan_to_spec` at the link's settings: seed 1's throne room has
  no stage (a dais spanning one end wall to wall), nor seed 2's; seed 3 is the first. Room_11,
  152.3 x 234 x 90 u, one door (west, corr_6 from room_9); the stage along the east end, x 906
  to 944 (38 u deep) by y -128 to 106, 7.65 u high, its steps on its west front; the boss point
  on it (z 142.7, the floor 135). The link builds and passes the walk check in one attempt. The
  Props (the throne and its braziers) were not re-read.
- The numbers over seeds 1-160, per race, are in the slice's
  [archive](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/archive.md).

</details>

## Surfaces and light

Textures, materials, liquids and light.

### Step 483: A painted zone on the site

[Step 483](../pillars/P-5-look-and-feel/slices/S-483-accepted-packs/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-483-Req-8](../pillars/P-5-look-and-feel/slices/S-483-accepted-packs/requirements.md#s-483-req-8).
Waiting on your look
([task 9](../pillars/P-5-look-and-feel/slices/S-483-accepted-packs/cards/09-look.md)).

#### What changed

The pictures you accepted from the art pipeline were only ever seen on contact sheets. No zone
was drawn with them. Now a link can ask for the accepted art pack by name, and the zone's walls,
floors and ceilings are drawn with its pictures. A new page on the site lists one zone for every
dungeon theme and says how many of its surfaces the pack paints.

Nothing changes unless a pack is asked for: a plain link builds the zone it always built.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). The link asks for the pack itself
(`pack=painted_all`); you can also pick it under Textures, in the Art pack list.

#### 483.1 A fortress drawn with the accepted pictures (seed 1)

This is for how the accepted pictures read together in a real room: do the walls, the floor and
the ceiling look like one hand-made place, and does each picture sit right where it is laid. The
link starts you in **room_2**, a barracks with pillars and two doorways. Look at the walls, then
down, then up, then walk through a doorway.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_theme=fortress&room_count=12&seed=1&pack=painted_all&generate=1&focus=room_2)
- To see the other themes, open the [art pack baseline page](https://findar.github.io/eq_s3d/baseline.html?pack=painted_all).
  It takes a minute to fill. Each row has a link that builds that theme's zone with the pack.
  This is a thing to open, not a check.

- [ ] **[MUST]** Do the walls, the floor and the ceiling look like they belong to one place, made by one hand?
- [ ] **[MUST]** Do the wall's stone rows run level, with no seam or jump where one picture meets the next?
- [ ] **[SHOULD]** Do the carved bands on the walls and the frames round the doorways sit where you would expect them?
- [ ] **[SHOULD]** Does the room still read as EverQuest, not as a newer, smoother game?

#### Known, not this step

- Water, slime and lava are not in the pack. They are drawn as before; another step owns them
  ([step 421](../pillars/P-5-look-and-feel/slices/S-421-painted-liquids/requirements.md)).
- A few surfaces have no accepted picture yet, so the generator still draws them: three of the
  tomb's carved wall pieces and the mine's wet rock floor. The baseline page names them.
- Props and doors are not part of the pack. The link builds with no Decor.

<details>
<summary>Reference</summary>

- The request: `{"mode": "controls", "seed": 1, "pack": "painted_all", "controls": {"zone_type":
  "dungeon", "dungeon_theme": "fortress", "room_count": 12}}`. Built through the server's
  generate on this branch: validated in one attempt, both gates passed
  (`python -m pytest tests/test_pack_baseline.py -q -m slow -k fortress`).
- The pack: [`packs/painted_all`](../../packs/painted_all/SOURCE.md), 52 pictures, as committed
  in `0047a789`.
- Fortress, seed 1, 12 rooms: 7 of 7 surface materials from the pack (`fortress_wall`,
  `fortress_floor`, `fortress_ceiling`, `fortress_frieze_wall`, `fortress_panel_wall`,
  `fortress_doorframe_wall`, `doorway_wall_wood_trimsheet_wall`). Room_2: a barracks
  140 x 98 u, 34 u tall, four pillars, corridors `corr_0` and `corr_1`.
- The baseline (`GET /api/pack_baseline`, pinned in
  [`styles/pack_baseline.json`](../../styles/pack_baseline.json): 12 rooms, seed 1 for every
  theme), counted on this branch:

  | Theme | From the pack | Not painted |
  |---|---|---|
  | fortress | 7 of 7 | |
  | war_city | 4 of 5 | `liquid_water` |
  | warren | 3 of 5 | `liquid_slime`, `rail_clear` |
  | temple | 6 of 7 | `liquid_water` |
  | tomb | 6 of 9 | `craft_skull_wall_wall`, `craft_trim_knuckles_wall`, `craft_trim_sill_wall` |
  | wizard_lair | 6 of 7 | `liquid_water` |
  | corrupted_sanctum | 5 of 7 | `liquid_slime`, `liquid_water` |
  | mine_delve | 6 of 9 | `liquid_lava`, `liquid_water`, `water_rock_floor` |
  | sunken_ruin | 5 of 6 | `liquid_water` |
  | lava_forge | 4 of 5 | `liquid_lava` |
  | ice_keep | 4 of 4 | |
  | cave | 3 of 5 | `liquid_water`, `rail_clear` |
  | All | 59 of 76 | |

  `rail_clear` is the see-through panel of a railed well: it has no picture to paint.
- Opened once in a browser on the site's build served from the lead's machine (2026-12-24): the
  link built in one go with all 7 materials from the pack, and the baseline page filled in about
  a minute. How it looks was not judged.

</details>

### Tomb ceiling: long roof slabs

[Step 482](../pillars/P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md). Waiting on your look.

#### What changed

A tomb's ceiling used to be small bricks laid in a zigzag. That zigzag is a paving pattern, so the ceiling looked
like a floor hung overhead. Real tombs are roofed with long stone slabs laid from wall to wall. The tomb's ceiling is
now drawn as big slabs in rows, each row shifted half a slab, a step darker than the walls.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). The link opens the zone looking at its first room, with
drawn pictures (`textures=recipe`). Look up.

#### TC.1 A tomb room's ceiling

This is for whether the ceiling reads as a roof of stone slabs, and whether it sits well over the tomb's walls.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=tomb&seed=3&textures=recipe&generate=1&focus=room_0)

- [ ] **[MUST]** Does the ceiling read as a roof of big stone slabs, not as a floor?
- [ ] **[SHOULD]** Is the ceiling a little darker than the walls, without looking like a different stone?

<details>
<summary>Reference</summary>

| What | Before | Now |
|---|---|---|
| Recipe | `vault`, barrel, herringbone bricks | `vault`, barrel, running bond, `block` 256 x 128 |
| Colour in the theme's file | (128, 120, 108) | (72, 70, 68) |
| Ceiling as drawn (average) | | about (76, 60, 45), brightness 62 |
| Wall as drawn (average) | | (80, 70, 60), brightness 71 |

Known, not this step: the colour pass makes a smooth picture warmer than one with many joints, so the
ceiling is a little browner than the walls.

</details>

### Step 487: An ossuary's bone walls, shelves and cornice

[Step 487](../pillars/P-5-look-and-feel/slices/S-487-ossuary-walls/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-487-Req-1](../pillars/P-5-look-and-feel/slices/S-487-ossuary-walls/requirements.md) to S-487-Req-6. Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-487-ossuary-walls/cards/04-look.md)).

#### What changed

A tomb's bone rooms looked like wallpaper: small skulls, all the same, in neat rows. Now the skull is drawn like a
real one, and bone ends are packed close. There are four walls: stacked bones with two bands of skulls, bones set in
mortar with pillars of long bones, a wall of skulls, and bones on wooden shelves. Under the ceiling runs a stone
band with a rope and a row of carved skulls, where rows of bone ends used to be.

These are the drawn stand-in pictures. The painted ones come later, from the art pipeline, for you to pick.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link opens a tomb looking at a bone room, with drawn
pictures (`textures=recipe`). Stand in the room and look at the walls, then up at the band under the ceiling.

#### 487.1 The three bone walls

This is for whether the walls read as a real ossuary, and whether the repeat catches the eye.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=tomb&seed=6&textures=recipe&generate=1&focus=room_1): stacked bones
- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=tomb&seed=5&textures=recipe&generate=1&focus=room_1): bones in mortar, with pillars
- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=tomb&seed=3&textures=recipe&generate=1&focus=room_1): a wall of skulls

- [ ] **[MUST]** Do the skulls read as skulls from across the room?
- [ ] **[MUST]** Does each wall read as bones stacked by hand, not as wallpaper?
- [ ] **[SHOULD]** Can you look along a wall without one skull or bone standing out again and again?

#### 487.2 Bones on shelves

This is for whether the shelves read as wooden shelves holding skulls and bones.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=tomb&seed=15&textures=recipe&generate=1&focus=room_1)

- [ ] **[MUST]** Do the boards and the upright read as wood, with skulls standing on them?
- [ ] **[SHOULD]** Is no bone or skull cut in two by the upright?

#### 487.3 The stone band under the ceiling

This is for whether the band reads as carved stone that belongs in a bone room. Use any link above and look up.

- [ ] **[MUST]** Does the band read as stone with a rope and carved skulls, not as bones?
- [ ] **[SHOULD]** Does it sit well between the bone wall and the ceiling?

<details>
<summary>Reference</summary>

| What | Before | Now |
|---|---|---|
| Stacked wall (`craft_ossuary_wall`) | a skull band in small bone ends | two bands of big skulls a tile, bone ends packed tight |
| Mortar wall (`craft_ossuary_cemented_wall`) | single bones in mortar | a field of bone ends, two pillars a tile of three long bones, a skull on each |
| Skull wall (`craft_skull_wall_wall`) | rows of small skulls | skulls of mixed size, bone ends in the gaps |
| Shelves (`craft_ossuary_shelves_wall`) | four tiers, posts that cut bones | three tiers, one upright a tile, nothing cut |
| Cornice | `craft_trim_knuckles_wall`, rows of bone ends | `craft_trim_skulls_wall`, a stone course, a rope, four carved skulls |
| Rooms | | seed 6, 5, 3 and 15, `room_1` |

Not checked on the site: the seeds were found by building the plan here, not by opening the links.

</details>
