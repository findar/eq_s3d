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

The list is two sittings. The first, in the browser, is about 25 minutes: 14 tests. Some share a
link, so do them while that dungeon is open: 493.1 with 504.3, 493.2 with 504.1, and 493.3 with
504.2. The second, [In the game client](#in-the-game-client), is about 15 minutes: 3 tests.

**Before you start.** A link to one room hides everything else, the passages out of it too. To
get it all back, untick **Focus** under **Overlays**. Untick **Room IDs** there too, or the room
names get very large.

## Contents

- [Rooms](#rooms)
  - [Step 502: Doorways in rock and halls with pillars](#step-502-doorways-in-rock-and-halls-with-pillars): 502.1, 502.2
  - [Step 488: Rough mine galleries](#step-488-rough-mine-galleries): 488.1
  - [Step 427: Sunken aisle and bare dais rooms](#step-427-sunken-aisle-and-bare-dais-rooms): 427.1, 427.3
  - [Step 426: Dais rooms read important](#step-426-dais-rooms-read-important): 426.2
- [Surfaces and light](#surfaces-and-light)
  - [Step 504: The light of a dungeon](#step-504-the-light-of-a-dungeon): 504.1, 504.2, 504.3
  - [Step 494: Stone that meets its edges](#step-494-stone-that-meets-its-edges): 494.1, 494.2
  - [Step 493: Rock rooms under rock roofs](#step-493-rock-rooms-under-rock-roofs): 493.1, 493.2, 493.3
- [In the game client](#in-the-game-client)
  - [Step 499: Opens in the game client](#step-499-opens-in-the-game-client): 499.1, 499.2, 499.3

## Rooms

Each room's shape, roof, floor and doorways.

### Step 502: Doorways in rock and halls with pillars

[Step 502](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/tasks.md) is part of [P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-502-Req-1](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/requirements.md#s-502-req-1),
[S-502-Req-2](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/requirements.md#s-502-req-2) and
[S-502-Req-3](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/requirements.md#s-502-req-3). Waiting on your look
([task 7](../pillars/P-5-look-and-feel/slices/S-502-doorways-and-halls/cards/07-look.md)).

#### What changed

A way into rock was a square black box. Now it has the shape you picked, with the top corners
cut, and the passage behind it is darker than the room. Big halls that stood empty now have
pillars of rough rock.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test).

#### 502.1 A mine's tunnel mouths, seen from across a room (seed 4)

This is for how a doorway in raw rock reads. This zone has 30 rooms, so it takes a minute or two
to build. Untick **Focus** and **Room IDs** first, so the passages behind the mouths show. Stand
by one wall of **room_17** and look across at the ways out. One has a wooden frame.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=mine_delve&seed=4&generate=1&focus=room_17)

- [ ] **[MUST]** Do the mouths read as openings somebody dug in the rock?
- [ ] **[MUST]** Does the dark behind a mouth look like a passage going on, and not like black paint on the wall?

#### 502.2 A forge's tall vault with pillars (seed 3)

This is for whether the pillars of a big hall look like part of it. Go to **room_11**, the tall
vault, one of the forge's two biggest halls. Walk round its pillars.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=lava_forge&seed=3&generate=1&focus=room_11)

- [ ] **[MUST]** Do the pillars look as if they belong in this hall, and not as if they were dropped in?

### Step 488: Rough mine galleries

[Step 488](../pillars/P-5-look-and-feel/slices/S-488-rough-walls/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-488-Req-9](../pillars/P-5-look-and-feel/slices/S-488-rough-walls/requirements.md#s-488-req-9).
It answers look 459.3, which failed on the walls a third time
([P-7-202](../pillars/P-7-engaging/OPEN.md#p-7-202)). Waiting on your look
([task 6](../pillars/P-5-look-and-feel/slices/S-488-rough-walls/cards/06-look.md)).

#### What changed

- **The walls break more often.** A dug gallery's wall now bends every 8 units, not every 16,
  so no stretch runs flat for long.
- **Bends are cut across.** On the outside of a bend the wall turns in two steps, not one
  hard corner.
- **Only the walls move.** The floors, the ceilings and the rooms stay where they were.
- **The mine has its own stone now.** Since then it wears black coal and a floor of coal dust
  ([step 496](../pillars/P-5-look-and-feel/slices/S-496-theme-materials/tasks.md)), and its
  zones are laid out anew. The second hall to walk is a different one for that reason.
- **Since then the rock has changed too.** Its picture is drawn twice as large, and both top
  corners of the tunnels are cut
  ([step 508](../pillars/P-5-look-and-feel/slices/S-508-fifth-look/tasks.md)).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). The zone has 30 rooms. Open the
**Map** to find the two halls named below.

#### 488.1 A mine's galleries read dug (seed 4)

This is for whether the mine's long halls now read as galleries dug along the ore. The
floors already passed, so they are not asked about again here.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=mine_delve&seed=4&pack=painted_all&generate=1)

Untick **Focus** first. Walk corr_2 (from room_4 to room_9) and corr_10 (from room_17 to room_23).
The Map shows where they are. It is the same zone as 502.1.

- [ ] **[MUST]** Do the walls of both halls look broken and rough, with no long flat face?
- [ ] **[MUST]** Where each hall bends, does the outside of the bend turn without one sharp edge?
- [ ] **[MUST]** Do these two read as galleries dug along the ore, and not as passages somebody built?

#### Known, not this step

- The inside of each bend is still one straight upright edge. Cutting it would push the wall
  past its own line.
- The floors are shaped as they were.

<details>
<summary>Reference</summary>

- The change: `4b84fff1` (the wall pieces go from 16 u to 8 u
  along a corridor that breaks) and `31bbc2ec` (the outside of each bend is cut across). The
  leaning walls of task 3 were dropped, so none of their change is in this look.
- Polygons: in the 30 corpus zones the first change touches, polygons rise by 0 to 5.4 %, under
  the 25 % limit. The bend cut adds no polygon.
- Moves: only the walls and the ceiling's line in corridors that break. No room, door or floor
  moves. Props set against a moved wall are set down again, with their lights.
- The link builds and passes the walk check. `tests/test_hall_length.py` builds corr_2 and
  corr_10 at seed 4.
- Re-pointed at S-496 task 3, which gave the mine its own surfaces and so laid seed 4 anew.
  corr_2 kept its two bends. corr_17 has no bent line any more, so corr_10 takes its place:
  two bends of 45 degrees, 107 u along its line. A lip across corr_17's ceiling was asked about
  here; it was not looked for by measure in corr_10.
- Not seen in the RoF2 client.
- Checked again on master `fe063597` (2026-12-31), built as the link builds it: corr_2 and
  corr_10 still join the same rooms.

</details>

### Step 427: Sunken aisle and bare dais rooms

[Step 427](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-427-Req-1](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-1) and
[S-427-Req-2](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/requirements.md#s-427-req-2)
([P-5-340](../pillars/P-5-look-and-feel/OPEN.md#p-5-340),
[P-5-352](../pillars/P-5-look-and-feel/OPEN.md#p-5-352)). Waiting on your look
([task 4](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/04-look.md)).

**427.1 is ready to look at again:** one raised side used to stop short of the wall and stand in two heights, and
[task 6](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/06-aisle-sides-reach.md)
fixed it. 427.2 passed. 427.3's walkway passed in the browser on
2026-12-23; only its throne is left, and it has moved: look again.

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

**Answered 2026-12-29: no.** The raised north side stood at two heights, with a gap at walkway level. Both are fixed
by [task 6](../pillars/P-5-look-and-feel/slices/S-427-sunken-aisle/cards/06-aisle-sides-reach.md): look again.

Go to **room_11**, the throne room. Its walkway runs west to east through the middle, from its
one door in the west wall; the floor along the south and the north walls is raised, with steps
down to the walkway. The north side now goes all the way round the jog in the wall, at one height.
It is lower than the south side, because the roof comes down over its corner.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&seed=13&generate=1&focus=room_11)

- [ ] **[MUST]** Does the middle walkway read as a sunken road through the room, lower than its sides?
- [ ] **[MUST]** Do both raised sides meet the walls cleanly, with no gap and nothing poking through?
- [ ] **[MUST]** Can you walk up the steps onto each raised side, and back down?

#### 427.3 An ogre throne room's aisle leads to the throne (seed 12)

**Answered 2026-12-29: no.** The throne stood well off the walkway's middle and a pillar was in the way. Both are
fixed by [step 426 task 6](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/06-throne.md): look again.

Go to **room_11**, the ogres' throne room. Its walkway runs east to west, from its one door in
the east wall. This room is raw rock, so its raised sides are two low swells of rock, one north
and one south, not built steps. The throne stands on the walkway's middle line at its west end,
and no pillar stands in the way, though three stand beside it. The throne is our own model now, so the site shows it. The link asks for Decor normal: with no Decor
(the page's default) no throne is placed.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=ogre&layout=graph&verticality=moderate&room_count=12&decor=normal&seed=12&generate=1&focus=room_11)

- [x] **[MUST]** Does the walkway read as the way through the room, with the sides raised above it? (Yes, 2026-12-23.)
- [ ] **[SHOULD]** Does the throne on the walkway look like a fair place for it?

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
- 427.3 and 426.2 re-read at S-426 task 6, built as the Server builds the link. Ogre 12
  room_11: 149.8 x 234 u, one door (east), two mounds (no steps), 13.3 u (south) and 9.0 u
  (north) high, the throne (15 u) at x -205.5, y 530.3 on the walkway's middle line, no pillar.
  Sarnak 3 room_11: the throne (15 u) on its 9 u plinth on the stage.
- 427.3 re-read at S-496 task 3, which gave the warren its own surfaces and so laid its zones
  anew (the link builds and passes the walk check in one attempt). Ogre 12 room_11: still the
  throne room with an aisle, 150 x 234 u, one door (corr_9, east), the north side 9.0 u high and
  the narrow south side 13.3 u, the throne on the walkway's floor at its west end, one pillar on
  the walkway.
- 427.1, 427.3 and 426.2 checked again on master `fe063597` (2026-12-31), built as their links
  build them: each still names the right room. Ogre 12 room_11 now has three pillars between the
  walkway's middle and the north side.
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

**The stage is back:** in the [23 December run](RESULTS-2026-12-23.md) a throne room had an ordinary dais and no stage.
[Task 5](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/05-stage-back.md) fixed that: a
jog in a wall no longer stops a room's stage. The link below stays on seed 3, which has its stage.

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

**Answered 2026-12-29: no.** From the door the throne was too small to draw the eye, and it stood beside its plinth.
[Task 6](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/06-throne.md) put it on the plinth and made it
taller. [Task 7](../pillars/P-5-look-and-feel/slices/S-426-dais-halls/cards/07-throne-dressing.md) then set things
around it to lead the eye: two fires on stands beside it, two banners on the wall behind it, and a runner
from the door to the stage. Look again.

The stage passed on 2026-12-17. Left: the throne on it. The throne room is now **room_11** in
seed 3: step 455 and its task 10 laid the fortresses out again (a sarnak with no theme builds a
fortress), and seed 1's throne room has no stage any more. The stage runs along the room's east end, with its steps down on its west front, and the throne stands on
its plinth in the middle of it. The throne is our own model now, so the site shows it. The link asks for Decor normal: with no
Decor (the page's default) no throne is placed.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=sarnak&layout=graph&verticality=moderate&room_count=12&decor=normal&seed=3&generate=1&focus=room_11)

- [ ] **[SHOULD]** Does the throne on the stage look like the room's focus from the doors?
- [ ] **[SHOULD]** Do the fires, the banners and the runner lead your eye to it, and look like they belong there?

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

### Step 504: The light of a dungeon

[Step 504](../pillars/P-5-look-and-feel/slices/S-504-dungeon-light/tasks.md) is part of [P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-504-Req-3](../pillars/P-5-look-and-feel/slices/S-504-dungeon-light/requirements.md#s-504-req-3). Waiting on your look
([task 5](../pillars/P-5-look-and-feel/slices/S-504-dungeon-light/cards/05-look.md)).

#### What changed

Each room's lamp has half the colour it had, so more of the stone's own colour shows. The hue
still tells the kind of room, and rooms are as bright as before.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link is the same as one in
[step 493](#step-493-rock-rooms-under-rock-roofs), so answer both while you are there.

#### 504.1 An ice keep's light (seed 3)

This is for the light in a cold place. Look round **room_11**, then fly into a few other rooms.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=ice_keep&seed=3&generate=1&focus=room_11)

- [ ] **[MUST]** Does each room's light suit it?
- [ ] **[MUST]** Can you still tell what colour the ice and stone are?

#### 504.2 A temple's light (seed 3)

This is for the light on laid stone and rock. Look round **room_10**, then fly to **room_3**, the
shrine with the pool.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=temple&seed=3&generate=1&focus=room_10)

- [ ] **[MUST]** Does each room's light suit it?
- [ ] **[MUST]** Can you still see the stone's own colour, and is it not too dark?

#### 504.3 A tomb's light (seed 3)

This is for the light in a dark theme. Each room has one lamp, so the side of a column turned
away from it is very dark. Look at the columns of **room_7** from both sides.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=tomb&seed=3&generate=1&focus=room_7)

- [ ] **[MUST]** Is the room's dark the good kind, with enough to see the stone by?
- [ ] **[MUST]** Does the dark side of a column still look like rock, and not like a black shape?

### Step 494: Stone that meets its edges

[Step 494](../pillars/P-5-look-and-feel/slices/S-494-stone-edges/tasks.md) is part of [P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-494-Req-2](../pillars/P-5-look-and-feel/slices/S-494-stone-edges/requirements.md#s-494-req-2) and
[S-494-Req-3](../pillars/P-5-look-and-feel/slices/S-494-stone-edges/requirements.md#s-494-req-3). Waiting on your look
([task 6](../pillars/P-5-look-and-feel/slices/S-494-stone-edges/cards/06-human.md)).

#### What changed

A doorway in a built wall has a row of the frame's stones across its floor, where it had a strip
of wall. The sides of pits and pools are cut from the room's own stone.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test).

#### 494.1 A tomb's doorstep (seed 3)

This is for how the floor reads where you pass through a door. Untick **Focus** first. In
**room_8**, turn round: a door is just behind where you start. Walk through it.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=tomb&seed=3&generate=1&focus=room_8)

- [ ] **[MUST]** Does the row of tan stone on the floor read as a doorstep?

#### 494.2 The sides of a lava pool (seed 3)

This is for whether a hole in the floor belongs to its room. Go to the pool in **room_1** and
look down its sides.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=lava_forge&seed=3&generate=1&focus=room_1)

- [ ] **[MUST]** Do the pool's sides look like the same rock as the room, cut down into it?

### Step 493: Rock rooms under rock roofs

[Step 493](../pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/tasks.md) is part of [P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-493-Req-1](../pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/requirements.md#s-493-req-1). Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-493-roofs-match-walls/cards/03-human.md)).

#### What changed

A room with walls of rock or ice could have a brick vault over it. Now its roof is the same
stone as its walls, and a rock roof's picture keeps its size where the roof slopes.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test).

#### 493.1 A tomb's hewn room (seed 3)

This is for whether a room cut from rock looks like one rock all round. Go to **room_7** and look
up, across and down.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=tomb&seed=3&generate=1&focus=room_7)

- [ ] **[MUST]** Do the walls, roof and floor look like one rock all round?
- [ ] **[MUST]** Do the columns and the swells in the floor look like part of that rock?

#### 493.2 An ice keep's hall (seed 3)

The same for ice. Go to **room_11**.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=ice_keep&seed=3&generate=1&focus=room_11)

- [ ] **[MUST]** Do the walls, roof, floor and columns look like one cave of ice?

#### 493.3 A temple's cave room (seed 3)

The same for a cave under a temple. Go to **room_10**, which has a big swell of rock in its floor.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&dungeon_theme=temple&seed=3&generate=1&focus=room_10)

- [ ] **[MUST]** Do the walls, roof and floor look like one rock all round?
- [ ] **[SHOULD]** Does it read as a cave, and not as a square room painted with rock?

## In the game client

What only the real game can show.

### Step 499: Opens in the game client

[Step 499](../pillars/P-9-engineering/slices/S-499-opens-in-both/tasks.md) is part of
[P-9, engineering](../pillars/P-9-engineering/PLAN.md), for
[S-499-Req-2](../pillars/P-9-engineering/slices/S-499-opens-in-both/requirements.md#s-499-req-2).
Waiting on your look
([task 3](../pillars/P-9-engineering/slices/S-499-opens-in-both/cards/03-look.md)).

#### What changed

No dungeon with today's pictures has been walked in the game yet. Here are three. Between them
they hold nearly every kind of thing a dungeon can have.

#### How to test

The server and client must be set up as in [the guide, part 4](../GUIDE.md#4-load-a-generated-zone).
The three levels are already built, in the `output\client3` folder of your main checkout. Open
`output\client3\LOAD.txt` there and run its lines in PowerShell: set-up, back up, then load. Then
start the server and log in with your GM character. Use a character no bigger than a human.

- Type `#zone` and the level's name to get in. Type `#goto` lines just as they are written.
- After a `#goto`, turn round until you see the thing named.
- Type `#invul on` first, so lava and falls can't hurt you.
- Keep GM speed off where you walk.

#### 499.1 The kobolds' tomb (arena)

This is for whether a small level of rock and bone works in the game.

- Open in the game: `#zone arena`
- Bone walls: `#goto 60 70 5`
- Green slime pool: `#goto 255 140 99`
- Fallen rock by the walls: `#goto 215 161 2`
- Locked door: `#goto 258 506 -76`. Type `#gm off` before you click it, then `#gm on`.
- Hidden wall: `#goto 240 560 -76`. It looks like plain rock. Walk into it.

- [ ] **[MUST]** Do you get in with no crash, and arrive standing on a floor?
- [ ] **[MUST]** Are the pictures sharp, with the rooms lit by their lamps and not all near-black?
- [ ] **[MUST]** Do the skulls and bones stand the right way up, and is every wall whole?
- [ ] **[MUST]** Does the slime move, and can you step down into it and back out?
- [ ] **[MUST]** Does the door stay shut when you click it?
- [ ] **[MUST]** Can you walk through the hidden wall into the room behind?
- [ ] **[SHOULD]** Do the things in the rooms (chests, candles, bones) show up and stand on the floor?
- [ ] **[MUST]** Did you never fall through a floor?

#### 499.2 The giants' forge (arena2)

This is for the biggest rooms we build, lava, and a drop.

- Open in the game: `#zone arena2`
- Lava: `#goto -40 440 4`. Find the glow and walk up to the edge.
- Hidden wall: `#goto 1521 360 14`. It looks like plain rock. Walk into it.
- Locked door: `#goto 2290 515 -243`. Type `#gm off` before you click it, then `#gm on`.
- Past the door, a drop: `#goto 2425 515 -243`. Walk on, away from the door, off the ledge.

- [ ] **[MUST]** Do you get in with no crash?
- [ ] **[MUST]** Can you still see the walls and roof of the huge rooms, with sharp pictures?
- [ ] **[MUST]** Does the lava move and look like lava?
- [ ] **[MUST]** Do the tunnels of raw rock, with their cut top corners, have no gaps you can see through?
- [ ] **[MUST]** Can you walk through the hidden wall?
- [ ] **[MUST]** Does the door stay shut when you click it?
- [ ] **[MUST]** Do you drop off the ledge and land on the floor below, not through it?
- [ ] **[MUST]** Did you never fall through a floor?

#### 499.3 The temple (brellsarena)

This is for water, a ladder, an open door and carved stone.

- Open in the game: `#zone brellsarena`
- Carved wreath and trim: `#goto 185 75 5`. Look at the walls.
- Water pool: `#goto -72 68 5`. Jump in.
- Ladder: `#goto -300 -54 -6`. Climb it.
- Door that opens: `#goto -296 185 -91`. Click it and walk through.

- [ ] **[MUST]** Do you get in with no crash?
- [ ] **[MUST]** Open the game's map: does it match the rooms round you, and does your arrow move the way you walk?
- [ ] **[MUST]** Are the carved wreath and trim sharp and the right way up?
- [ ] **[MUST]** Can you swim in the water, and get out again?
- [ ] **[MUST]** Can you climb the ladder to the top and step off?
- [ ] **[MUST]** Does the door open when you click it, and let you through?
- [ ] **[MUST]** Did you never fall through a floor?

#### Known, not this step

- The things in the rooms are our plain stand-in models.
- Without extra server maps, monsters would not find their way here
  ([P-3-6](../pillars/P-3-rof2-eqemu/OPEN.md#p-3-6)). Do not judge monsters.
- The export makes only locked doors. The one door that opens in the temple was made so by one
  extra line in `LOAD.txt`.

<details>
<summary>Reference</summary>

| Level | Theme and race | Seed, rooms | Holds |
|---|---|---|---|
| arena | tomb, kobold (the smallest race) | 7, 14 | bone walls (room_1 to room_3, room_12), slime (room_8), fallen rock (room_6), raw rock tunnels, hidden wall (room_11 to room_12), locked door (room_11 to room_13), a small one-way drop (room_7 to room_5), props, a moving picture (slime) |
| arena2 | lava forge, giant (the largest race) | 9, 14 | lava (room_1 and others), raw rock tunnels, hidden walls (room_8 to room_10; room_2 to room_5; room_1 to room_3), locked door and a 28 u drop (room_12 to room_13), props, a moving picture (lava) |
| brellsarena | temple, no race (human) | 5, 16 | carved wreath panel and key trim, water (room_5), ladder (room_7 to room_11), door (room_13 to room_15), props, a moving picture (water) |

- Made on 2026-12-31 on branch `agent/client3` (master `85d3bf250` and the tunnel mouth change
  `34ec49287`) with the accepted painted pictures, layout graph, verticality moderate, one lock,
  hidden walls many, decor normal:
  `python main.py generate <name> --dungeon-theme <theme> --dungeon-race <race> --rooms <n> --seed <seed> --locks 1 --hidden-walls many --decor normal`,
  then `python main.py export <build> --shortname <short>`.
- Each level passed the walk check (every room reached) and the format check (11 of 11) on the
  first try. The archives hold `.ter`, `.zon`, `.mod`, `.dds`, `.lit` and one animation list
  `.txt`, all kinds a stock zone has. No file is byte for byte one of the three stock zones'.
- Each `#goto` is the server's frame (x is the build's y, y the build's x), 5 u over a floor with
  headroom, checked on the built mesh.
- The generator's compass has not been checked against the game's.

</details>
