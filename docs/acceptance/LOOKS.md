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
  - [Step 455: Each theme its own layout](#step-455-each-theme-its-own-layout): 455.1, 455.3
  - [Step 369: Entry turns](#step-369-entry-turns): 369.4
- [Rooms](#rooms)
  - [Step 427: Sunken aisle and bare dais rooms](#step-427-sunken-aisle-and-bare-dais-rooms): 427.1, 427.3
  - [Step 426: Dais rooms read important](#step-426-dais-rooms-read-important): 426.2
  - [Step 406: Door width and ceiling](#step-406-door-width-and-ceiling): 406.3
  - [Step 401: Size mix and door places](#step-401-size-mix-and-door-places): 401.1
- [Surfaces and light](#surfaces-and-light)
  - [Panel bond: carved panels break the wall's joints](#panel-bond-carved-panels-break-the-walls-joints): PB.2, PB.3
  - [Fortress floor: worn flagstone](#fortress-floor-worn-flagstone): FF.1
  - [Step 62: District looks](#step-62-district-looks): 62.1
  - [Step 54: District purposes](#step-54-district-purposes): 54.1
- [The page and the map](#the-page-and-the-map)
  - [Step 417: Rule editor](#step-417-rule-editor): 417.3
  - [Step 378: District fill](#step-378-district-fill): 378.1
- [In the RoF2 client](#in-the-rof2-client)
  - [Step 364: Zone-in marker](#step-364-zone-in-marker): 364.3
  - [Step 363: Entry light](#step-363-entry-light): 363.4
  - [Step 346: Entryways](#step-346-entryways): 346.4
  - [Step 340: Hidden wall ends](#step-340-hidden-wall-ends): 340.4
  - [Step 326: Zone walls build](#step-326-zone-walls-build): 326.1
  - [Step 242: Ladder model](#step-242-ladder-model): 242.1, 242.2, 242.3, 242.4
  - [Step 224: Sharp pixels](#step-224-sharp-pixels): 224.1
  - [Step 126: Stair follow-ups](#step-126-stair-follow-ups): 126.1, 126.2, 126.3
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
[S-459-Req-1](../pillars/P-7-engaging/slices/S-459-hall-variety/requirements.md#s-459-req-1) and
[S-459-Req-2](../pillars/P-7-engaging/slices/S-459-hall-variety/requirements.md#s-459-req-2).
Waiting on your look ([task 4](../pillars/P-7-engaging/slices/S-459-hall-variety/cards/04-look.md)).


#### What changed

- **Each theme has its own hall length.** Before, every dungeon's halls between rooms were
  about the same length. Now a tomb, temple or wizard's lair has short halls, a fortress or
  war city middling ones, and a mine delve long galleries.
- **Some rooms open straight into each other.** In a tomb, temple, warren or wizard's lair, a
  few pairs of rooms share a wall with a short doorway through it and no hall between them.
- **A mine delve has none of those.** Its rooms sit far apart down long galleries.
- **A mine's halls bend like dug galleries.** On 2026-12-23 the mine's hall from room_4 to
  room_9 read as a plain passage with two square corners. Now a mine hall cut in rock takes no
  square corner where it has the room: it leaves a room straight, bends a little, runs on a
  slant, bends back and comes into the next room straight. A long straight one may snake a
  little from side to side instead
  ([task 10](../pillars/P-7-engaging/slices/S-459-hall-variety/cards/10-mine-galleries.md)).

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each zone has 30 rooms. Open the
**Map** to find the rooms named below, then walk them.

#### 459.3 A mine delve's galleries bend (seed 4)

This is for whether a mine's long halls read like galleries dug to follow the ore, and not
like built passages. A gallery here is a long hall cut in rock with no square corner: two
soft bends with a slanted run between them, or a line that snakes a little.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=mine_delve&seed=4&generate=1)

- [ ] **[MUST]** Walk corr_2 from room_4 to room_9, the hall that failed last time: does it
  bend twice, softly, with a slanted run between the bends and no square corner?
- [ ] **[MUST]** Walk corr_17 from room_3 toward room_6 (it ends at a drop into room_6): does
  it snake from side to side like a dug tunnel?
- [ ] **[MUST]** Do these two read as galleries dug along the ore, or still as plain passages
  with their corners cut off?
- [ ] **[SHOULD]** Does the mine feel spread out, with a walk between rooms that is long but
  not dull?

corr_26, from room_9 to room_13, keeps its two square corners on purpose: it is a built
passage between two built rooms, not a gallery cut in rock.

<details>
<summary>Reference</summary>

Hall lengths are door to door, in units, over the halls longer than a doorway; the medians
over more seeds are in the
[archive](../pillars/P-7-engaging/slices/S-459-hall-variety/archive.md#notes).

- Warren seed 2: 35 halls, median 62, 4 pairs of rooms wall to wall (room_2 and room_9,
  room_10 and room_3, room_7 and room_14, one more).
- Tomb seed 2: 31 halls, median 38, 3 pairs wall to wall (room_8, room_12, room_16, room_20
  in a row).
- 459.2 re-pointed at S-455 task 9 (the tomb's way down laid out again): seed 2 no longer
  passes the walk check (an open seam in room_29, a crypt), so the look moved to seed 18, the
  first seed from 2 that builds with three or more rooms wall to wall in a row (no seed from 3
  to 21 has four). Seed 18, straight lines door to door with `plan_to_spec`: 28 halls longer
  than a doorway, median 35, 4 pairs wall to wall (room_3, room_8 and room_15 in a row, room_7
  with room_14, room_24 with room_26).
- Mine delve seed 4: 31 halls, median 91, longest 214 (corr_1), no rooms wall to wall.
- 459.3 re-read on master `a42d14eb` (2026-12-22) with `plan_to_spec` at the link's settings
  (the link builds and passes the walk check in one attempt): corr_1, room_4 to room_8, is a
  stair tower up 95 u, so its 214 u is stairs, not a gallery. The longest level halls are
  corr_26 (room_9 to room_13) and corr_2 (room_4 to room_9), 104 u each, and corr_10 (98 u);
  corr_17 (110 u) ends in a drop. The look walks corr_2, 2.7 times the tomb's median hall.
- Medians at seeds 1-16, in room heights, before and after: tomb 8.8 → 6.2, warren 9.8 → 6.8,
  mine delve 8.6 → 12.0.
- 459.3 written again at S-459 task 10 (2026-12-23), read with `plan_to_spec` at the link's
  settings; the link builds and passes the walk check in one attempt, as seeds 1-24 do. Seed 4
  stays: its longest level hall, corr_17 (107 u, room_3 to room_6), takes a line that wanders
  (three bends of 17 to 37 degrees). corr_2 (room_4 to room_9, 104 u along its old legs of 42,
  20 and 42 u) now runs 32 u straight, bends 45 degrees, runs 28 u on the slant, bends back and
  runs 32 u straight: 92 u in all. Before, it had no line because its rock is hewn, and only
  rough rock had a tunnel to wind by. Seed 4's level halls of 60 u or more with a corner: 8 of
  11 took a line before, 10 of 11 now (corr_2 and corr_24, room_12 to room_20, are new;
  corr_26 is built). Over seeds 1-16: 78 of 141 before, 122 of 141 now. No room or door moved.

</details>

### Step 455: Each theme its own layout

[Step 455](../pillars/P-7-engaging/slices/S-455-theme-grammars/tasks.md) is part of
[P-7, Engaging](../pillars/P-7-engaging/PLAN.md), for
[S-455-Req-1](../pillars/P-7-engaging/slices/S-455-theme-grammars/requirements.md#s-455-req-1).
Waiting on your look ([task 6](../pillars/P-7-engaging/slices/S-455-theme-grammars/cards/06-look.md)).

**Hold off on 455.1 and 455.3 for now:** in the [23 December run](RESULTS-2026-12-23.md) the tomb at seed 3 went down by one
long stair tower, past a dead-end branch of nine rooms, and at seed 5 the fortress's wings each
ended at the courtyard, with the throne below it.
[Task 9](../pillars/P-7-engaging/slices/S-455-theme-grammars/cards/09-tomb-way-down.md) and
[task 10](../pillars/P-7-engaging/slices/S-455-theme-grammars/cards/10-fortress-round.md) fix
those and re-point these seeds. 455.2 and 455.4 passed.

#### What changed

- **Tombs, mines and fortresses no longer share one layout.** Before, every theme grew its rooms
  from the same plan and only added a few rooms of its own. Now each of these three has a plan of
  its own, held to numbers measured from the hand-made zones:
  - **A tomb** is one long way down, with small dead-end crypts off it and almost no second way
    round. The vault is at the bottom.
  - **A mine delve** is shafts going down, Level after Level, with one gallery off each landing.
    The galleries run a long way off on their own.
  - **A fortress** has a gatehouse that opens into a big courtyard, with wings round it that loop.
    The keep, with the throne room, is up the far side.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each zone has 30 rooms, so open the
**Map** first to see the whole shape, then walk part of it in 3D.

#### 455.1 A tomb is one long way down (seeds 3 and 4)

This is for whether a tomb's plan reads as a tomb: a way that keeps going down, crypts off it
that end after a room or two, and the vault at the bottom.

- [Link to test, seed 3](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=tomb&seed=3&generate=1)
- [Link to test, seed 4](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=tomb&seed=4&generate=1)

- [ ] **[MUST]** On the map, is there one clear way from the entrance down to the vault?
- [ ] **[MUST]** Do the side rooms feel like small crypts you poke into and come back out of?
- [ ] **[SHOULD]** Walking it, does it feel like you keep going deeper?

#### 455.3 A fortress has a courtyard with wings round it (seeds 3 and 5)

This is for whether a fortress's plan reads as a castle: one gate in, an open courtyard just
past it, and wings round it that you can walk round, not only into and back out of.

In both zones the courtyard is **room_1**, just past the gatehouse (room_0). The Map names it
**battle_arena**: that is its room type, as a fortress's courtyard is built as a battle arena.
One way round: from room_1 into room_3, on through room_6 and room_4, and back into room_1. The
throne room, room_29, is up in the keep, several Levels over the courtyard.

- [Link to test, seed 3](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=fortress&seed=3&generate=1)
- [Link to test, seed 5](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=30&dungeon_theme=fortress&seed=5&generate=1)

- [ ] **[MUST]** Do you come in through one gate straight into a big open courtyard?
- [ ] **[MUST]** Do the wings round it loop, so you can walk round and not only back the way you came?
- [ ] **[SHOULD]** Does the throne room feel like it's up in the keep, at the far end?

<details>
<summary>Reference</summary>

Dry-run means over seeds 0-39 at 30 rooms, checked by
[`tests/test_theme_grammars.py`](../../tests/test_theme_grammars.py); each set's header has the
full bands ([tomb](../../rules/topology/tomb.toml), [delve](../../rules/topology/delve.toml),
[fortress](../../rules/topology/fortress.toml)).

| measure | tomb | mine delve | fortress | classic_eq |
|---|---|---|---|---|
| loops per room | 0.067 | 0.066 | 0.199 | 0.13 |
| dead-end share | 0.36 | 0.287 | 0.138 | 0.23 |
| Level changes on the way | 2.95 | 3.9 | | 2.2 |
| farthest off the way | 2 | 3.3 | | 4.2 |
| hubs (4 links or more) | | | 5.9 | 3.8 |

Step 459 re-laid the halls, so the seeds were checked again on master `ec4b1748`, over seeds
0-39 at 30 rooms:

| case | seeds that have it | the links |
|---|---|---|
| tomb: the way from the entrance never climbs a Level and ends at the vault, on its lowest | 33 of 40 | 2 and 3 kept |
| mine: the way down never climbs a Level | 37 of 40 | 2 kept; 3 climbs back up one, so 5 |
| fortress: the courtyard joins the gatehouse and is one of the 3 biggest rooms | 13 of 40 | 3 kept; 2's is the 9th biggest, so 5 |

455.4 moved to seed 5, the first seed where all three have their case. Every link above builds
through the walk gate.

S-455 task 9 laid the tomb's way down again: a lost stair's stand-in skips the fewest Levels
(seed 3 at 16 rooms went down by one 277 u tower), the trunk grows a chamber in line instead of
a second placeholder, and the vault is down a stair hall from its antechamber. Built with
`plan_to_spec` over seeds 0-39 at 30 rooms, the tomb case above holds in 40 of 40, and at 16
and 30 rooms no link on the way from the entrance to the vault is more than one Level apart
(before: 1 and 9 zones). Seed 2 no longer passes the walk check (an open seam in room_29, a
crypt), so 455.1 is seeds 3 and 4, the next that have the case and build; 455.4's tomb (seed
5) still has it and builds.

S-455 task 10 walked the fortress round: a hall joins the two wings' roots, so the courtyard,
the wings' first rooms and that hall make a ring; the way never goes down a stair to the keep,
and the throne is up a stair hall from its antechamber. Built over seeds 0-39 at 16 and 30
rooms, the throne's floor is not under the courtyard's and the courtyard is on a loop in every zone
(before: the throne's floor under the courtyard's in 13 and 7 zones, the courtyard on no loop
in 36 and 37), and the fortress case above holds in 40 of 40 at 30 rooms. 455.3's seeds 3 and
5 and 455.4's fortress (seed 5) keep it and build through the walk gate.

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

406.1 (an ogre warren's domes and doors) passed on 2026-12-23. 406.3 is ready: in the
[23 December run](RESULTS-2026-12-23.md) two of the gnoll warren's roofs lay nearly flat, and
[task 6](../pillars/P-5-look-and-feel/slices/S-406-door-width-ceiling/cards/06-warren-roofs.md)
has fixed that.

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

#### 406.3 A gnoll warren's uneven roofs (seed 1)

Walk the gnoll warren. Every room's roof should rise and fall now. Look up in **room_2** (a big
storeroom), **room_8** (a small storeroom) and the throne room, **room_10**, then in any other
room you pass.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=gnoll&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_2)

- [ ] **[MUST]** Does the roof rise and fall across room_2, room_8 and room_10, not lie flat?
- [ ] **[MUST]** Does every other room's roof vary too, none of them flat?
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
- Re-checked on master `b1a55bb2` (2026-12-17), both links validated in one attempt; the roof
  read from each room's Outline (room height less floor lift and roof drop at each vertex, by
  distance from the wall; walls under 0.15 of the way in, middle past 0.6). The rooms moved
  again: the throne room is room_10 in both warrens, and room_5 is a small collapsed gallery.
  Ogre: domes drawn in room_0, 2, 5, 6, 8, 9 and 11, none in the throne room_10. Roof by the
  walls over the middle: room_8 0.57 (19 against 33 u), room_6 0.77, room_9 0.78, room_11 0.81,
  room_2 0.84 (39 against 47 u), room_0 0.86, room_5 0.87, room_10 0.97. Doorways that widen:
  room_2's corr_7, room_8's corr_13, room_9's corr_0 ramp and room_10's corr_6 ramp; corr_8 and
  corr_9 (room_2 down to room_5 and room_6) are pit stairs. Gnoll: the share of a room's roof
  dropped by more than 0.15 of its height: room_7 0.43, room_8 0.37, room_1 0.26, room_11 0.25,
  room_2 0.24 (its roof falls to 12 u of its 37 u), room_10 (throne) 0.06, room_5 0.01.
- 406.1 re-read on master `a42d14eb` (2026-12-22) the same way (roofs from each room's Outline,
  doorways from `door_flares`, both on `plan_to_spec` at the link's settings; the link builds
  and passes the walk check in one attempt). The rooms changed kind when step 459 laid the
  warrens out again: room_8 and room_2 are storerooms, room_9 and room_11 collapsed galleries;
  the throne room is still room_10 (228.5 u square, 90 u high). Roof by the walls over the
  middle: room_9 0.63 (21 against 33 u), room_6 0.77, room_11 0.77 (26 against 33 u), room_0
  0.84, room_2 0.88 (44 against 50 u), room_8 0.89, room_5 0.95, room_3 0.96, room_1 0.98,
  room_4 0.99, room_10 1.00; room_7's is lower over the middle (70 against 63 u). So the test
  looks at room_9, room_11 and room_2. Every level hall's and ramp's doorway widens, 4.2 to
  4.9 H on 3 H halls; the pit stairs are corr_3 (room_10 to room_5), corr_7 (room_1 to room_5)
  and corr_9 (room_2 to room_6).
- After S-406 task 6 (a race's roof stays up only at each door's collar and Bridge slot, and a
  gnoll's falls over the room's own noise; `add_relief`'s `race_roof`, `RACE_FLAT` and
  `_race_fall` in [`generators/outline.py`](../../generators/outline.py)), and S-401 task 5's
  second hall (room_4 in the ogre warren). Read on `plan_to_spec` at the links' settings; both
  links validate in one attempt. The share of each room's roof (by plan area, as the mesh fans
  each Cell) below 0.85 of its peak, before and after. Gnoll: room_0 0.04 to 0.31, room_1 0.12
  to 0.45, room_2 0.08 to 0.26, room_3 0.33 to 0.35, room_4 0.12 to 0.38, room_5 0.06 to 0.37,
  room_6 0.12 to 0.29, room_7 0.14 to 0.35, room_8 0.00 to 0.28, room_9 0.08 to 0.49, room_10
  0.12 to 0.28, room_11 0.07 to 0.42. Ogre (domed rooms only): room_0 0.11 to 0.77, room_2 0.19
  to 0.65, room_5 0.10 to 0.40, room_6 0.09 to 0.29, room_8 0.20 to 0.34, room_9 0.36 to 0.64,
  room_11 0.23 to 0.76. Rooms 1, 3, 4, 7 and 10 draw no dome and stay flat. Headroom stays at
  least two bodies in both.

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

**Hold off for now:** in the [23 December run](RESULTS-2026-12-23.md) the great hall stood out, but the rooms under it were all
about one size.
[Task 5](../pillars/P-5-look-and-feel/slices/S-401-size-mix-doors/cards/05-warren-size-mix.md)
fixes that and re-points the seed.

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

Walk the ogre warren. Its great hall is the throne room **room_10**. Under it stands a second
hall, the collapsed gallery **room_4**, then two big storerooms, **room_7** and **room_2**. Most
of the other rooms are small.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=ogre&dungeon_theme=warren&verticality=moderate&room_count=12&seed=1&generate=1&focus=room_10)

- [ ] **[MUST]** Does room_10 stand out as a great hall, and room_4 as a second hall, clearly
  bigger than the rooms after it?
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
- Re-checked on master `b1a55bb2` (2026-12-17; the link validated in one attempt), box sizes:
  the ogre warren's great hall is now the throne room **room_10**, 229 x 229 u (25.4 H square);
  then room_4 (storeroom) 152 x 190 u, room_2 (collapsed gallery) 114 x 152 u, room_6 190 x 76 u;
  the rest 76 to 114 u a side, and room_5 is a 76 u square gallery.
- A raced zone's huge room is drawn at the footprint band's top (26 H long, the short side 26 H
  over the root of its drawn aspect); with no other room at `HALL_LEAD` of its floor, a second
  hall is drawn there (`embed.second_hall`, S-401 task 5: a huge room, else a large one, else the
  biggest drawn, its long side the band's top); the classes under it run from the band's floor (8 H) so a
  medium room is the race's mix under the hall in area, no deeper than 9.2 H; they draw with no
  upward tail. The class sides in H, tiny to huge: giant 8.0, 9.7, 12.8, 17.9, 26; gnoll and
  kobold 8.0, 9.3, 12.3, 17.3, 26; sarnak 8.0, 9.0, 11.6, 16.6, 26; froglok 8.0, 8.2, 9.4,
  13.3, 26; goblin, troll, ogre and lizardman 8.0, 8.1, 9.3, 13.2, 26.
- The measures are step 394's, on the built mesh, over seeds 1-20, moderate, 12 rooms, each
  race's home theme: the task 1 commit holds the before and after tables against stock.
- Re-read after S-401 task 5 (the second hall; floor areas from each room's Outline, on
  `plan_to_spec` at the link's settings; the link validates in one attempt): room_10 (throne)
  38,100 u², room_4 (collapsed gallery, 152 x 228 u) 24,000, room_7 19,400, room_2 18,700,
  room_3 15,300, room_1 14,700, room_5 11,200, room_0 8,100, the other four 4,800 to 5,400. The
  biggest room under the hall has 2.1 times the median floor under it (1.3 before); over seeds
  0-19 the least is 2.1 and the mean 3.6 (before 1.4 and 3.0; stock Oggok's p90 room over its
  median, 2.7).

</details>

## Surfaces and light

Textures, materials, liquids and light.

### Panel bond: carved panels break the wall's joints

A small change to [`generators/textures/matched.py`](../../generators/textures/matched.py), with no slice of its own.
Waiting on your look.

#### What changed

A carved panel is a big square stone set into a wall. Its two sides used to line up with the upright joints of the
stones over it and under it, so one joint ran straight on through three rows of stone, like a crack. A mason never
does that. Now the panel slides a little sideways so its sides fall in the middle of the stones over and under it. It
also tries not to leave a thin sliver of stone beside it.

#### How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each link opens the zone looking at its first room.

**What a carved panel looks like.** It is one square stone slab, about as wide as two or three wall stones, with a
picture cut into it. It sits in the middle of a plain stretch of wall, between a door and a corner. Its foot is about
knee high and its top is a little over head height. Under it there is one row of plain stones, and over it the wall
goes on in plain rows.

**Why you could not find one before.** These two links used to build with the default pictures. The default wall
picture for a tomb and a wizard's lair shows no rows of stone, so the build leaves the panels out. The links now ask
for drawn pictures (`textures=recipe`), which do have panels.

**What to check.** Stand in front of the panel. Look at its left side and its right side. Then look at the row of
stones just over the panel and the row just under it. Each of those rows has upright joints between its stones.

#### PB.2 A tomb's panels

The tomb's stones are big, laid a third of a stone over each other. Its panel has an urn cut into it. This is for
whether a panel's sides look right on big stones.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=tomb&seed=3&textures=recipe&generate=1&focus=room_0)

- [ ] **[MUST]** Does each side of the panel meet the row over it and the row under it in the middle of a stone, not at an upright joint?
- [ ] **[SHOULD]** Are the cut stones beside the panel wide enough to look like real stones, not slivers?

#### PB.3 A wizard's lair's panels

Small bricks. Its panel has a crescent moon cut into it. This is for the same thing on small stones.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&dungeon_theme=wizard_lair&seed=1&textures=recipe&generate=1&focus=room_0)

- [ ] **[MUST]** Does each side of the panel meet the row over it and the row under it in the middle of a brick, not at an upright joint?

<details>
<summary>Reference</summary>

| Item | Value |
|---|---|
| The rule | `layout` moves the panel sideways by `_off_the_perpends`: the smallest move, within one course's height either way, that keeps both sides furthest from the upright joints (`perpends`) of the course over and the course under, and keeps a side on, or well away from, the upright joints of the courses the panel cuts |
| The test | [`tests/test_matched_walls.py`](../../tests/test_matched_walls.py) `test_a_panels_sides_break_the_joints_over_and_under_it`: each side at least a quarter of a course's height from every such joint |
| Panel box, left to right (px of 256), on the drawn (`procedural`) walls at the test's colours | temple 76.8..179.2 → 89.2..191.6; tomb 85.3..170.7 → 101.7..187.0; wizard's lair 80..176 → 92..188; fortress 80..176, not moved (its sides already broke the joints) |
| On the pack's wall pictures (a build's default) | every wall with a panel moves a few px, the fortress too: fortress 74.7..181.3 → 77.0..183.7, temple 74.7..181.3 → 84.0..190.7 |
| Not changed | the panel's size and rows, the frieze, and [`generators/mesh/rooms.py`](../../generators/mesh/rooms.py), which reads the same box |
| Rooms with panels (checked 2026-12-23 on master `99dd025a`, `textures=recipe`) | tomb seed 3: room_0 (the first room; panel 4.1 to 12.2 units over its floor), and seven more; wizard's lair seed 1: room_0 (4.6 to 15.1 units over its floor) and eleven more |
| With the default pictures | no tomb or wizard's lair wall has a frieze or a panel: the library's wall picture shows no courses, so `apply_wall_sets` leaves them out (`matched_layout` is `None`); the temple and the fortress keep theirs |

</details>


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
and the hall into it starts at room_5.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=12&size=medium&verticality=moderate&districts=1&district_plan=tomb,sunken_ruin&seed=4&generate=1)

- [ ] **[MUST]** When you cross from room_5 into room_6, does the light change colour (green in the tomb, blue-green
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
| 62.1 as laid out now (seed 4) | re-read at master `594e46e7` with `plan_to_spec` at the link's settings (the link builds and passes the walk check in one attempt). The zone was laid out again since, so the hall between the Districts is `corr_5`, from room_5 (the tomb's vault, hue 145, level 0.44) to room_6 (a flooded gallery, hue 180, level 0.29); room_1 and room_3 are both tomb rooms now. Tomb room_0 to room_5 all hue 145, sunken ruin room_6 to room_11 all hue 180; its boss room_11 is still an inner sanctum |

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

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=graph&room_count=16&verticality=moderate&districts=1&district_plan=temple,temple,temple&seed=11&generate=1)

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
| 54.1's zone | seed 11, re-read at master `594e46e7` with `plan_to_spec` at the link's settings (the link builds and passes the walk check in one attempt): District 0 `temple` lit (room_0 to room_4), District 1 `temple_ruined` faint (room_5 to room_10, in from room_4), District 2 `temple_abandoned` dim (room_11 to room_15, in from room_9); `layout.rooms` Districts 0, 1, 2, none differing from `rooms[*].district`. Light saturation 0.50, 0.27 and 0.37; light level 0.61 to 1.00, 0.14 to 0.27 and 0.15 to 0.29 |
| 54.1's seed | 54.1 was seed 3 until the zone was laid out again: there District 2 is now as built, so only two states show. Seeds 4 to 10 also give two states (District 2 as built in each); seed 11 is the first from 3 with all three |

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

#### 417.3 Change the storeroom dais and build with it

**What it's for:** a change you save in the editor shows up in the next build. A dais now goes
only in a room the build picks as a dais room before it sizes the room, and the recipe's dais
chance sets how often a storeroom is picked. So raising that chance gives more storerooms a dais.

First build the zone as it is: the link below (race goblin, rooms 12, seed 3). On the Map, three
rooms are labelled storeroom, and only one of them (room_4) has a dais. Then set storeroom's dais
**chance** to **1** (leave share at 0.2) and click **Save**. Use the box on the right with the
same race, rooms and seed, and **Build in the viewer**. Now six rooms are labelled storeroom, and
four of them (room_1, room_4, room_5 and room_7) have a dais at the far end, each about a sixth of
the floor. The two small storerooms, room_6 and room_11, have none.

A save now shows in two places
([task 6](../pillars/P-1-web-app/slices/S-417-rule-editor/cards/06-save-sign.md)). The **Save**
button is grey until you change something. When you click it, it reads **Saving…** for a second
or two, then turns green and reads **Saved ✓**, then goes grey again until your next change. The
line under the file name turns into a bold green bar that flashes and reads
"✓ Saved rooms/layouts.toml at" with the time. If a save does not work, that line turns red and
says why, and Save stays lit.

- Open <https://findar.github.io/eq_s3d/rules.html?file=rooms/layouts.toml>, then
- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&dungeon_race=goblin&layout=graph&room_count=12&seed=3&generate=1)

- [ ] **[MUST]** After you click Save, does the button turn green and read "Saved ✓", then go grey?
- [ ] **[MUST]** Does the line under the file name flash green and read "✓ Saved rooms/layouts.toml at" with the time?
- [ ] **[SHOULD]** Is the save plain to see without hunting for it?
- [ ] **[MUST]** After the save, do more storerooms have a dais than before (four, not one)?
- [ ] **[SHOULD]** Does each of those daises stand at the room's far end, away from its door?
- [ ] **[MUST]** Back in the editor, set chance back to 0.3 and Save. Does it show the save again, and does the build go back to one storeroom dais?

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
- Seed 3 goblin, 12 rooms, `graph` layout, on master `b1a55bb2` (2026-12-17; the link validated
  in one attempt): as the file stands, storerooms room_4 (a plinth), room_6 (a dais, 0.14 of its
  floor, 5.1 u) and room_11 (nothing). With storeroom's dais `chance = 1` (read through
  `plan_to_spec` with the edited file): storerooms room_4 (nothing), room_5 (dais 0.17, 8.6 u),
  room_6 (dais 0.14) and room_11 (dais 0.15, 7.1 u); room_5 and room_11 are drawn bigger,
  84 u square. The chance reaches the build through `room_layouts.dais_odds` (the mean over a
  kind's recipes), which draws the dais rooms before their size. `share = 0.4` alone moves a dais
  only a little (0.18 to 0.22 of the floor), so the test leaves it.
- Re-read on master `a42d14eb` (2026-12-22) with `plan_to_spec` at the link's settings, after
  the warrens were laid out again (the link builds and passes the walk check in one attempt): as
  the file stands, storerooms room_4 (a dais, 84 u square), room_6 and room_11 (both 56 u square,
  nothing). With storeroom's dais `chance = 1` (a copy of the file, read the same way): six
  storerooms, room_1 (dais 7.8 u high), room_4 (6.5 u), room_5 (5.1 u, and a boulder), room_7
  (8.8 u), each dais 0.12 to 0.18 of its floor, and room_6 and room_11 with nothing.
- A save on the lead's local server now reaches a look link it built before: the warm answer's
  key reads the rule and style files too (`warm_key` in [`server/app.py`](../../server/app.py)).

</details>

### Step 378: District fill

[Step 378](../pillars/P-4-true-layout/slices/S-378-district-fill/tasks.md) is part of
[P-4, True layout](../pillars/P-4-true-layout/PLAN.md), for
[S-378-Req-1](../pillars/P-4-true-layout/slices/S-378-district-fill/requirements.md#s-378-req-1),
[S-378-Req-2](../pillars/P-4-true-layout/slices/S-378-district-fill/requirements.md#s-378-req-2) and
[P-4-17](../pillars/P-4-true-layout/OPEN.md#p-4-17).
Waiting on your look ([task 3](../pillars/P-4-true-layout/slices/S-378-district-fill/cards/03-look.md)).

**Hold off for now:** in the [23 December run](RESULTS-2026-12-23.md) the District colours and the key held, but some room
words ran together or hung out of their rooms.
[Task 5](../pillars/P-4-true-layout/slices/S-378-district-fill/cards/05-map-labels.md) fixes that.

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
- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&layout=classic&room_count=30&verticality=moderate&districts=1&district_relationship=intrusion&district_plan=corrupted_sanctum,sunken_ruin,tomb&seed=2003&generate=1)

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

#### 126.1 A spiral that goes round three times

A human dungeon of 12 rooms. The stair from room_10 up to room_8 climbs about 13 human heights round a center post,
going round three times. (Floors now mostly sit 78 u apart, so no spiral near this seed climbs far enough to go round four times.)

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&room_count=12&seed=5&generate=1)

- [ ] **[MUST]** Use **Map** to find room_10 and room_8. Is the stair between them labelled "spiral"?
- [ ] **[MUST]** Walk up the stair from room_10 to room_8 and back down. Can you do it without jumping or falling?
- [ ] **[MUST]** Does it go round the center post more than once, with the steps of the next turn over your head?
- [ ] **[MUST]** On every step, is there room over your head, with the turn above closed off by a ceiling (no gap
      where you can see or fall into it)?
- [ ] **[MUST]** Where the stair leaves the corridor at the bottom and the top, is the wall closed round it (no
      gap to the outside, and no opening into the corridor on the turns in between)?
- [ ] **[SHOULD]** Does it look like a spiral stair someone built in a tower?

#### 126.2 A tower whose flights start a step apart

A human dungeon of 12 rooms at Dramatic. The stair from room_10 up to room_8 is a tower whose flights are a little too
short to stack straight over each other, so each one starts a step sooner than the one below.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=11&generate=1)

- [ ] **[MUST]** Use **Map** to find room_10 and room_8. Is the stair between them labelled "stair tower"?
- [ ] **[MUST]** Walk up it from room_10 to room_8 and back down. Can you do it without jumping or falling, turning at
      every landing?
- [ ] **[MUST]** Is there room over your head all the way, on the steps and the landings?
- [ ] **[SHOULD]** Does it still look like the stair towers of [step 118](../pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md), just a few steps
      longer?

#### 126.3 Room over your head walking down

The same dungeon as 126.2. The stair from room_2 down to room_1 is a tower walked down.

- [Link to test](https://findar.github.io/eq_s3d/?mode=controls&zone_type=dungeon&room_count=12&verticality=dramatic&seed=11&generate=1)

- [ ] **[MUST]** Walk down the stair from room_2 to room_1. Is there as much room over your head at the end of each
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

Re-read on master `b1a55bb2` (2026-12-17, through the server's generate, each validated in one attempt): seed 4 now
has no spiral (corr_1 room_1 to room_2 is a tower), and seed 6 at Dramatic no short tower. Most climbs between two
floors are now 78 u. From seed 4, the first with a spiral is seed 5: corr_9 room_8 to room_10, 78 u down, 8 flights,
3 turns. From seed 6 at Dramatic, the first with a short tower is seed 11: corr_8 room_10 to room_8, 96.9 u up,
10 flights, staggered 12 u; its corr_6 room_2 to room_1 is a tower walked down, 78 u, 8 flights (corr_1 room_7 to
room_10, 73 u down, is a short tower walked down).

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
