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

- [Graph layout](#graph-layout)
  - [Step 459: Halls that vary](#step-459-halls-that-vary): 459.3
  - [Step 369: Entry turns](#step-369-entry-turns): 369.4
- [Rooms](#rooms)
  - [Step 427: Sunken aisle and bare dais rooms](#step-427-sunken-aisle-and-bare-dais-rooms): 427.1, 427.3
  - [Step 426: Dais rooms read important](#step-426-dais-rooms-read-important): 426.2
- [Surfaces and light](#surfaces-and-light)
  - [Fortress floor: worn flagstone](#fortress-floor-worn-flagstone): FF.1
  - [Tomb ceiling: long roof slabs](#tomb-ceiling-long-roof-slabs): TC.1
- [In the RoF2 client](#in-the-rof2-client)
  - [Step 364: Zone-in marker](#step-364-zone-in-marker): 364.3
  - [Step 363: Entry light](#step-363-entry-light): 363.4
  - [Step 346: Entryways](#step-346-entryways): 346.4
  - [Step 340: Hidden wall ends](#step-340-hidden-wall-ends): 340.4
  - [Step 326: Zone walls build](#step-326-zone-walls-build): 326.1
  - [Step 242: Ladder model](#step-242-ladder-model): 242.1, 242.2, 242.3, 242.4
  - [Step 224: Sharp pixels](#step-224-sharp-pixels): 224.1
  - [Step 102: Stair labels](#step-102-stair-labels): 102.2
  - [Step 90: Stair maps](#step-90-stair-maps): 90.2
  - [Step 84: Zone row and doors](#step-84-zone-row-and-doors): 84.1
  - [Step 47: The zone row](#step-47-the-zone-row): 47.1, 47.2
- [Questions for you](#questions-for-you)
  - [Step 347: Design review](#step-347-design-review): 347.1, 347.2, 347.3, 347.4, 347.5, 347.6

## Graph layout

How the rooms and passages join: the highest layer, so these come first.

### Step 459: Halls that vary

[Step 459](../pillars/P-7-engaging/slices/S-459-hall-variety/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-459-Req-1](../pillars/P-7-engaging/slices/S-459-hall-variety/requirements.md#s-459-req-1).
Waiting on your look ([task 4](../pillars/P-7-engaging/slices/S-459-hall-variety/cards/04-look.md)).

#### What changed

- **A mine's long halls are dug, not built.** The last look found two mine halls with soft
  bends but a laid floor (stone tiles in one, wet flagstones in the other) and smooth walls, so
  they read as paved passages with the corners cut off.
- **Bare rock under foot.** A mine hall cut in rock now has a rock floor from door to door,
  whatever floor the rooms at its ends have. The floor changes at the room's doorway, in one
  hard line.
- **Rougher walls.** A hall cut in smooth-hewn rock had nearly flat walls. Now every dug hall's
  walls step in and out as much as a rough cave passage's do
  ([task 11](../pillars/P-7-engaging/slices/S-459-hall-variety/cards/11-dug-galleries.md)).
- **The bends are as before.** A dug hall still leaves a room straight, bends, runs on a slant
  and bends back ([task 10](../pillars/P-7-engaging/slices/S-459-hall-variety/cards/10-mine-galleries.md)).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). The zone has 30 rooms. Open the
**Map** to find the rooms named below, then walk the halls between them.

#### 459.3 A mine delve's galleries read dug (seed 4)

This is for whether a mine's long halls read like galleries dug to follow the ore, and not
like built passages. A dug gallery has bare rock under foot, walls that step in and out and
are never one long flat face, and bends that are soft, with no square corner.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=mine_delve&seed=4&generate=1)

- [ ] **[MUST]** Walk corr_2 from room_4 to room_9: is the floor bare rock all the way, with
  no stone tiles?
- [ ] **[MUST]** In corr_2, do the walls look broken and rough, with no long flat face and no
  single sharp edge at the two bends?
- [ ] **[MUST]** Walk corr_17 from room_3 toward room_6 (it ends at a drop into room_6): is its
  floor bare rock too, with no flagstones, bricks or planks?
- [ ] **[MUST]** Do these two read as galleries dug along the ore, or still as passages
  somebody built?
- [ ] **[SHOULD]** Where a gallery's rock floor meets a room's laid floor at the doorway, does
  the hard line look right?

#### Known, not this step

- corr_26, from room_9 to room_13, keeps its laid floor and its two square corners on
  purpose: it is a built passage between two built rooms, not a gallery.
- The rooms keep their own floors. A mine room with flagstones still has them.
- A dug wall is still made of flat pieces about 16 units long that stand straight up. If the
  walls still look too smooth, that is the next thing to change, and it is in the
  [archive's Notes](../pillars/P-7-engaging/slices/S-459-hall-variety/archive.md#notes).

<details>
<summary>Reference</summary>

- Read with `plan_to_spec` at the link's settings at [task 11](../pillars/P-7-engaging/slices/S-459-hall-variety/cards/11-dug-galleries.md)
  (2026-12-23). The link builds and passes the walk check in one attempt, as seeds 1-24 do.
  Seed 4 stays: its longest level hall, corr_17 (107 u), shows the change.
- corr_2 (room_4 to room_9, 92 u along its line, two 45 degree bends): the rougher of its two
  rooms is hewn, so its break was 0.05 of its width (walls in by up to 0.9 u) and its floor the
  theme's flagstones, `dungeon_floor`. Now its break is 0.15 (up to 2.7 u) and its floor
  `dungeon_rock_floor`.
- corr_17 (room_3 to room_6, 107 u, three bends of 17 to 37 degrees): cut in rough rock, break
  0.12, but its floor was the flooded gallery's stained flagstones, `water_floor`. Now its
  break is 0.15 and its floor `water_rock_floor`, rock in the same wet colour.
- Seed 4's level halls of 60 u or more: 13 dug and 2 built. Dug with a laid floor: 10 before,
  0 now. Breaks before 0.05 to 0.14; now 0.15 for all 13. corr_27 (room_9 to room_14) is built
  on room_9's side of a seam and dug past it, and wears rock on its whole floor.
- Seeds 1-16, level halls of 60 u or more: 222 dug. A laid floor: 104 before (96 flagstones,
  8 a flooded gallery's), 0 now. A break under 0.12: 98 before, 0 now (215 at 0.15, 7 above).
- A break is how far a wall steps in, over the hall's width, drawn afresh about every 16 u.
  0.15 is the rough wall style's own break; 0.167 is the most that leaves two body heights
  clear in a hall three wide. No room or door moved.

</details>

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

#### 369.4 Walk in, in the game

Seed 1: an L off `room_0`'s south wall with a cut corner (it eases about 10 degrees, then turns about 80).

- The link: build the zone from [this link](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1),
  export it, and walk it on the local server with [the guide](../GUIDE.md#4-load-a-generated-zone).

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

### Fortress floor: worn flagstone

A small change to [`rules/themes/fortress.toml`](../../rules/themes/fortress.toml), with no slice of its own.
Waiting on your look.

#### What changed

A fortress floor used to be pale polished marble with veins. That is a palace floor. Real castle floors are worn
stone slabs: big grey-brown flags, scuffed by boots. The fortress floor is now drawn as flagstone, laid in rows with
each row shifted half a slab, in the theme's own floor colour.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). The link opens the zone looking at its first room, with
drawn pictures (`textures=recipe`), so you see the floor this change draws and not a library picture.

#### FF.1 A fortress room's floor

This is for whether the floor reads as a castle's floor and sits well with the fortress's block walls.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=fortress&seed=1&textures=recipe&generate=1&focus=room_0)

- [ ] **[MUST]** Does the floor read as worn stone slabs, not polished marble?
- [ ] **[SHOULD]** Does the floor's colour sit well with the walls, neither much paler nor much darker?

<details>
<summary>Reference</summary>

| What | Before | Now |
|---|---|---|
| Recipe family | `polished`, veined, stack bond, 85 x 85 | `flagstone`, running bond, slabs 85 x 64, grain 0.5 |
| Colour | the row's own pale grey (176, 176, 178) | the theme's floor colour (95, 88, 80) |
| Pinned builds that moved | | `dungeon_graph`, `dungeon_ladder`, `dungeon_giant`, `districts_intrusion`, `generate_dungeon`, `dungeon_big`, `cp_doors` |

</details>

## In the RoF2 client

Looks only the game can answer, on the local server ([`docs/GUIDE.md`](../GUIDE.md)). Most also have a browser link to build the zone.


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
| Colour | (128, 120, 108) | (104, 98, 90) |

</details>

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

- The link: build the zone from [this link](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)
  (seed 1, the zone 364.1 used), export it, and open it on the local server with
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

- The links: build [the plain dungeon](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)
  (seed 1, the zone 363.1 used), export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Then do the same with
  [the cave](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_theme=cave&decor=normal&seed=17&generate=1&focus=room_4)
  (seed 17, the zone 363.3 used).

- [ ] **[MUST]** When you zone in, is the passage around you lit, not pitch dark?
- [ ] **[SHOULD]** In the cave's `room_4` (a crystal grotto, the cave's boss room), do the crystals by the walls show their colours?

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

- The links: build [the Z passage](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=9&generate=1)
  (seed 9, the zone 346.1 used), export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Then, if you like, do the same with
  [the L passage](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&seed=1&generate=1)
  (seed 1, the zone 346.2 used).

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

- The link: build the zone from [this link](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&hidden_walls=many&seed=20&generate=1),
  export it, and walk it on the local server with [the guide](../GUIDE.md#4-load-a-generated-zone). (Seed 6, the
  zone 340.1 used, no longer has a one-way wall; seed 20 is the first from it with a one-way back door and a secret
  room. Find the corridors on the Map.)

- [ ] **[MUST]** In `room_5`, walk into `corr_10`'s wall. Do you pass through into the corridor?
- [ ] **[MUST]** Turn round and walk back. Do you bump into a solid wall?
- [ ] **[MUST]** Walk to the far end and into `room_3`'s wall. Do you pass through into `room_3`?
- [ ] **[MUST]** From `room_3`, walk back into that spot. Is it solid?
- [ ] **[MUST]** Walk `corr_4` (its hidden wall is in `room_2`, the way into the secret room `room_4`) both ways. Do you pass through both ways?
- [ ] **[SHOULD]** On the in-game map (**Ctrl+M**), is a wall line drawn across each hidden doorway, both ends of `corr_10` too?

If the game lets you walk back through a one-way wall, or blocks you going in, say which: the game then treats a
wall's two sides alike, and a one-way wall needs another build.

#### Known, not this step

- A one-way wall you can see through from one side (step 329's kind) is not offered any more.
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

Re-read on master `b1a55bb2` (2026-12-17, through the server's generate, validated in one attempt): seed 6 now has
only `corr_9`, a two-way secret wall (`room_2` to `room_1`). From seed 6 up, the first with a one-way back door and a
secret room is seed 20: `corr_10` shortcut, one way `room_5` to `room_3` (flat, its `end` `room_3`); `corr_4` secret,
panel in `room_2`; `corr_8` secret, panel in `room_9`. 340.4 moved to seed 20.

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

Follow [How to run a test](README.md#how-to-run-a-test). Test 326.1 is in the game, on the local server.

#### 326.1 Does the invisible wall work in the game?

This is the big one. The browser view flies, so it can't tell if a wall stops you. Only the game can. We
don't yet know which of two hidden looks the game treats as a solid, unseen wall, so this test tries both.

- The link: build the zone from [this link](https://findar.github.io/eq_s3d/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:vista&seed=31337&generate=1)
  (a wilderness with a zone line to the north and a vista to the east), export it, and walk it on the local server with
  [the guide](../GUIDE.md#4-load-a-generated-zone). Then ask the lead for the second build (the same zone with
  the wall's look switched to the other one) and walk that too.

- [ ] **[MUST]** Walk east across the plain to where the land keeps going. Does something you can't see stop you?
- [ ] **[MUST]** Is the wall truly invisible (no grey or black sheet, no shimmer) when you look at it and
      through it?
- [ ] **[MUST]** Walk north up to the zone line. Do you zone before anything stops you?
- [ ] **[MUST]** Run, jump and back into the wall from a few angles. Does it hold every time?
- [ ] **[SHOULD]** Jump as high as you can near the wall, or levitate. Does it still hold, up to the ceiling?
- [ ] **[SHOULD]** Say which of the two builds passed: the first (Boundary) or the second (Alpha), or both.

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

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=wilderness&size=small&edges=N:zoneline,E:river&seed=224&generate=1)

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
  (`NEAREST_SAMPLER` in `exporters/gltf/preview.py`). Every other texture has no sampler, so the glTF default (linear, mipmapped,
  repeat) applies as before. The `.eqg` is unchanged.
- Viewer: three.js's GLTFLoader reads the sampler; `web/src/scene.ts` only sets anisotropy and doesn't override the
  filters.
- Sidecar: each `library` entry in the Texture_Manifest (`textures`) has `library_png`, the pack PNG's path from the
  repo root, for example `assets/textures/kenney-retro-fantasy/floor_ground_grass.png`.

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

A human dungeon of 30 rooms with six climbs: one spiral stair (room_1 down to room_2) and five stair towers, over
three map layers. Every one of those stairs climbs from one layer to the next. It is the same zone as
[90.2](#step-90-stair-maps). (This test used to look for seven climbs. The rooms were laid out again, and the zone
now has six.)

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

Then put it in the game, as in [step 84](#step-84-zone-row-and-doors):

1. In the side panel's **Export** row, leave the target at **arena** and press **Export to arena**.
2. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)). It copies the map files
   (`maps\arena*.txt`) into the client's `maps` folder, after moving the stock ones aside.
3. Restart the server, or type `#reload zone arena` in game, then `#zone arena`.
4. Open the map window (the **EQ** button, then **Map**).

- [ ] **[MUST]** Show the middle floor's layer. Do you see all six stair labels: "Spiral_stair" once and
      "Stair_tower" five times?
- [ ] **[MUST]** Show the lowest floor's layer. Do you see four "Stair_tower" labels?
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

102.2 re-read on master `b1a55bb2` (2026-12-17, through the server's generate, validated in one attempt): seed 11 now
builds six climbs: Spiral_stair corr_8 (room_1 at -9.6 down to room_2 at -87.6) and Stair_tower corr_6 (room_6 to
room_4) between the top and middle floors; Stair_tower corr_9, corr_10, corr_18 and corr_20 between the middle and
the lowest (-165.6). Labels read back from the written map files: the top file 2 (Spiral_stair, Stair_tower, with
Entrance), the middle 6 (Spiral_stair, Stair_tower 5), the lowest 4 Stair_tower (with Boss).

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

A human dungeon of 30 rooms with six climbs: one spiral stair (room_1 down to room_2) and five stair towers. It is
the same zone as [38.2](../pillars/P-2-traversable/slices/S-38-vertical-travel/tasks.md) and [102.2](#step-102-stair-labels).
(This test used to look for seven climbs. The rooms were laid out again, and the zone now has six.)

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&room_count=30&seed=11&generate=1)

Then put it in the game, as in [step 84](#step-84-zone-row-and-doors):

1. In the side panel's **Export** row, leave the target at **arena** and press **Export to arena**.
2. Follow its `INSTALL.txt` ([GUIDE step 4](../GUIDE.md#4-load-a-generated-zone)). It copies the map files
   (`maps\arena*.txt`) into the client's `maps` folder, after moving the stock ones aside.
3. Restart the server, or type `#reload zone arena` in game, then `#zone arena`.
4. Open the map window (the **EQ** button, then **Map**).

- [ ] **[MUST]** Do you see a small blue-green label on each of the six stairs: "Spiral_stair" once and
      "Stair_tower" five times? (Each stair has a label on both layers it passes through, at the same spot, so with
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
Re-read again on master `b1a55bb2` (2026-12-17): six climbs, 12 stair labels; see [102.2](#step-102-stair-labels).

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

Nothing new in the game. [Step 47](#step-47-the-zone-row) gives an export the sky and fog of
real zones of its kind, and this step added tests for it. This test looks at a kind step 47 did
not: an outdoor dungeon's sky and fog. (Its fortress door test went with the stock doors, which
builds no longer use since [step 465](../pillars/P-9-engineering/slices/S-465-packs/tasks.md).)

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

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=outdoor_dungeon&size=small&seed=84&generate=1)

- [ ] **[MUST]** Is there a sky overhead?
- [ ] **[MUST]** Is the fog dark and a little purple, like Mistmoore's, not pale grey like the
      Arena's?
- [ ] **[MUST]** Do the far walls of the fort fade into the fog, closer than open land would?
- [ ] **[SHOULD]** Try to summon a mount (a horse), which only works outdoors. Does it work?

<details>
<summary>Reference</summary>

The zone row values come from `styles/zone_row.json` ([step 47](#step-47-the-zone-row)).

| Test | What the SQL sets | Value |
|---|---|---|
| 84.1 | zone row, outdoor dungeon (8 stock zones: Crushbone, Mistmoore, Unrest, Karnor, ...) | `time_type` 5, `sky` 0, `castoutdoor` 1, clip 50-1350, fog 55, 25, 60 at 10-1150 |

To see what the SQL set, in the `peq` database:

```sql
SELECT time_type, sky, castoutdoor, minclip, maxclip, fog_red, fog_green, fog_blue,
       fog_minclip, fog_maxclip FROM zone WHERE short_name='arena' AND version=0;
SELECT doorid, name, pos_x, pos_y, pos_z, heading, size FROM doors
WHERE zone='arena' AND version=0 ORDER BY doorid;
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

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&seed=47&generate=1)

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

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=wilderness&size=small&seed=47&generate=1)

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
