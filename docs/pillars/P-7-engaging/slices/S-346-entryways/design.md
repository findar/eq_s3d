# Design — S-346 Entryways (roadmap step 346)

> Requirements: [S-346-Req-1](requirements.md#s-346-req-1) (the survey, task 1) and
> [S-346-Req-2](requirements.md#s-346-req-2) (the build, task 2). The survey:
> [`scripts/entryway_survey.py`](../../../../../scripts/entryway_survey.py).

The user, 2026-12-07: "one other thing we should consider, almost every everquest dungeon has
some kind of entryway, usually a Z or L shape connecting to the first room."

## How it was measured

Read only: the client's zone files in `F:\everquest_rof2` and the local EQEmu database
(`F:\emu\server`, the `zone`, `zone_points` and `doors` tables). Run it with
`python scripts/entryway_survey.py --plots <dir> --json <file>`; the full printout is in
task 1's commit.

- **Where the player lands.** The front door: the zone-in from the outdoor zone a player walks
  in from (Befallen from the Commonlands, Chardok from the Burning Woods), else the safe point.
- **The floor.** Step 6's 4 u floor raster, every walkable piece kept.
- **The first room** is the first floor at least twice as wide as the passage where the player
  lands, and never under 40 u. A fixed 40 u was tried first: it called Permafrost's and
  Chardok's 40 u entry halls rooms.
- **The entryway** is the passage from the zone-in's dead end (the floor behind the player)
  to the first room, cut short where the passage forks, ahead or behind. A cave whose first
  room is far off keeps only the zone-in's own passage. Its centreline is simplified as the
  tunnel survey's (step 23). A turn counts at 45 degrees or more: no turn is **straight**, one
  is an **L**, two the opposite way round are a **Z**, two the same way are a **U**, three or
  more are **winding**. A passage that climbs 12 u or more is also a stair.
- 46 zones were named: Classic to Velious, the s3d Luclin and GoD dungeons, and four `.eqg`
  dungeons. 44 were measured (see "What wasn't measured").

## What stock does

**Almost every classic dungeon has one, as the user said.** Of the 28 Classic to Velious zones
measured, 24 drop the player in a passage and 1 (Howling Stones) in a room. Kedge Keep,
Permafrost and the Qeynos catacombs gave no reading (see below). Later zones drop
the player in a room more often: 6 of 16 (Akheva, Grimling, Vex Thal, Necropolis, Tacvi, the
Frost Crypt). Most of those are entered by a teleport or an instance.

**Shapes.** Over the 44 front doors:

| Shape | Count, turns of 45 deg or more | Count, turns of 60 deg or more | Classic to Velious, 45 deg |
|---|---|---|---|
| Z | 9 | 8 | 6 |
| L | 6 | 11 | 5 |
| straight | 7 | 9 | 3 |
| U | 1 | 1 | 1 |
| winding | 11 | 5 | 9 |
| room (no passage) | 7 | 7 | 1 |
| none (no reading) | 3 | 3 | 3 |

- **Z and L together are the most common shape.** Counting turns of 60 degrees or more, they
  are 19 of the 34 passages (56%), and straight is 9 (26%).
- **Many winding ones are a Z or an L with a bend added.** A bend of 45 to 60 degrees counts as
  a turn in the first column but not in the second. Four of the 11 winding passages become a Z
  or an L once those bends drop out (Unrest, Paw, Kael, Ssraeshza).
- **Z and L come about equally.** At 45 degrees the count is 9 Z to 6 L; at 60 degrees it is 8 Z
  to 11 L.
- **A turn is close to square.** The L and Z turns read p10/p50/p90 56/80/90 degrees.

**Size.** Over the 34 passages, in u and in body heights H of the zone's race (6 u for human,
goblin, gnoll and lizardman, 5 for froglok and kobold, 9 sarnak, 22 giant, 21 dragon;
`semantics.RACE_HEIGHT`, iksar read as lizardman, orcs as human):

| Measure | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|
| length (u) | 102 | 126 | 209 | 443 | 583 |
| length (H) | 15 | 20 | 31 | 59 | 89 |
| width (u) | 12 | 20 | 27 | 36 | 52 |
| width (H) | 2.1 | 2.9 | 3.6 | 5.9 | 7.9 |
| headroom (u) | 12 | 14 | 20 | 40 | 99 |
| headroom (H) | 2.0 | 2.3 | 3.1 | 6.0 | 13.7 |
| leg (u, every run) | 21 | 31 | 48 | 93 | 136 |
| rise (u) | 0 | 0 | 1 | 6 | 38 |

- **The Z and L passages alone** run 102/184/569 u (p10/p50/p90), are 15/28/46 u wide, and have
  legs of 23/48/192 u.
- **The small Z shape is the classic look.** High Keep's legs are 22/60/23 u, the Hole's
  29/48/21, Blackburrow's 73/34/23 and Nagafen's Lair's 21/38/41: two short stubs of about 3 to
  7 H, joined by a jog of about 6 to 10 H.
- **An L has two legs of about 7 to 23 H.** Najena's are 80/44 u, Droga's 76/75, Cazic-Thule's
  84/136 and Ikkinz's 70/38.
- **Most are level.** 8 of 34 climb 12 u or more, all caves, the big halls of Kael and Chardok,
  or ruins: Lower Guk, Sol A, Sebilis, Chardok, Kael, Velketor, Crystal Caverns and the Warrens.
- **The first room** has a side (the square root of its floor area) of 58/110/222 u.

**Per race.** Only the human-sized group has enough zones for a band of its own (17 zones:
width 17/27/44 u, length 102/150/507 u). Every other race has one to three zones. The bands go
by H, which is how the generator sizes corridors already. The giants' Kael (60 u wide, 2.7 H)
and the sarnaks' Chardok (44 u, 4.9 H) fit the H bands.

**The ends.**

- **The zone-in end is a dead end.** Of the 34 passages, 14 have their zone line in the dead
  end behind the player, 16 end blind, and 3 at a door (Tower of Frozen Shadow's mirror,
  Ikkinz's teleporter, the Dranik catacombs' door). The Warrens is cut at a fork behind its safe
  point.
- **The player lands near that end.** They stand a median 23% of the way along the passage
  (p25 to p75: 11% to 46%).
- **The far end** reaches the first room in 21 of 34 passages and a fork in 13. The forks are
  caves and big multi-way halls.
- **A door or gate stands on the passage** in 7: Cazic-Thule, Sebilis, Ssraeshza, Crystal
  Caverns, Qvic, the Dragon Crypt and Ikkinz.

### Per zone

`back / end` is what stands at the zone-in end and at the far end. Legs, length, width,
headroom, rise and room side are in u.

| Zone | Race | Arrival | Shape | Legs | Length | Turns (deg) | Width | Headroom | Rise | Back / end | Room side |
|---|---|---|---|---|---|---|---|---|---|---|---|
| befallen | default | safe | straight | 20/36 | 56 | +34 | 12 | 14 | 0 | zoneline / room | 68 |
| guktop | froglok | safe | straight | 25 | 25 | - | 12 | 14 | 0 | zoneline / room | 48 |
| gukbottom | froglok | safe | U +stair | 20/24/12/100 | 155 | -31, +54, +60 | 12 | 14 | 15 | zoneline / fork | 54 |
| soldunga | kobold | from lavastorm | winding +stair | 36/30/46/19/28 | 159 | -77, +62, +76, +41 | 12 | 14 | 17 | zoneline / fork | 57 |
| soldungb | dragon | safe | Z | 21/38/41 | 100 | -57, +84 | 12 | 12 | 1 | zoneline / fork | 142 |
| unrest | default | from cauldron | winding | 23/55/50/40/21/44/108/92/17/56 | 506 | -30, +89, -88, +46, +43, -16, +16, +45, +45 | 20 | 20 | 0 | dead end / room | 180 |
| mistmoore | default | safe | L | 47/24/72/41 | 184 | -52, -34, -35 | 30 | 12 | 4 | dead end / fork | 123 |
| najena | default | from lavastorm | L | 80/44 | 124 | +66 | 36 | 50 | 0 | zoneline / room | 91 |
| crushbone | orc | safe | Z | 40/136/72/57 | 306 | -39, +88, -79 | 52 | 41 | 0 | dead end / room | 270 |
| kedge | default | safe | none | - | - | - | - | - | - | - | - |
| permafrost | goblin | from everfrost | none | - | - | - | - | - | - | - | - |
| runnyeye | goblin | from misty | winding | 53/138/87/32/35/21 | 367 | +42, +25, +93, +86, -59 | 27 | 11 | 1 | dead end / fork | 61 |
| cazicthule | lizardman | safe | L | 84/136 | 220 | -84 | 28 | 12 | 0 | zoneline / room | 130 |
| blackburrow | gnoll | safe | Z | 73/34/23 | 131 | +81, -80 | 23 | 12 | 0 | dead end / room | 150 |
| paw | gnoll | from southkarana | winding | 48/108/42/17/21 | 236 | +50, +57, -84, -51 | 20 | 16 | 1 | zoneline / room | 60 |
| highkeep | default | from highpass | Z | 22/60/23 | 105 | +52, -72 | 20 | 14 | 0 | zoneline / room | 112 |
| hole | default | from paineel | Z | 29/48/21 | 97 | +79, -69 | 12 | 12 | 0 | dead end / room | 89 |
| qcat | default | from qeynos | none | - | - | - | - | - | - | - | - |
| sebilis | iksar | safe | Z +stair | 34/428/124/48 | 634 | +37, -89, +78 | 36 | 40 | 78 | dead end / fork | 104 |
| karnor | iksar | from dreadlands | L | 34/188/79 | 302 | +38, -88 | 36 | 105 | 0 | dead end / fork | 119 |
| charasis | iksar | safe | room | - | - | - | - | - | - | - | 120 |
| chardok | sarnak | from burningwood | winding +stair | 99/110/102/146/196/83/80 | 816 | +89, -93, -64, +85, +20, +95 | 44 | 40 | 50 | dead end / room | 82 |
| droga | goblin | from frontiermtns | L | 76/75 | 151 | +93 | 20 | 16 | 0 | zoneline / room | 82 |
| dalnir | iksar | from warslikswood | winding | 76/32/30/124/16/31/32/16/27/39/67/28 | 519 | -38, +69, -32, +29, +50, -77, -30, -53, +82, +45, -39 | 12 | 14 | 0 | dead end / fork | 86 |
| kael | giant | from eastwastes | winding +stair | 79/116/138/69/90 | 493 | +76, -49, -56, -31 | 60 | 100 | 40 | zoneline / fork | 201 |
| velketor | default | safe | winding +stair | 70/39/94/32 | 234 | -63, -91, +61 | 36 | 160 | 33 | zoneline / room | 116 |
| crystal | default | safe | winding +stair | 31/36/24/61/48/127/142 | 469 | -49, -40, -46, -38, -36, -48 | 27 | 32 | 96 | zoneline / fork | 57 |
| frozenshadow | default | safe | straight | 18/132 | 150 | -24 | 20 | 16 | 6 | door / room | 59 |
| akheva | default | from maiden | room | - | - | - | - | - | - | - | 418 |
| grimling | default | safe | room | - | - | - | - | - | - | - | 527 |
| ssratemple | default | from thegrey | winding | 34/16/40/35/32 | 157 | -51, -29, -78, +77 | 20 | 16 | 0 | zoneline / room | 150 |
| vexthal | default | from umbral | room | - | - | - | - | - | - | - | 373 |
| griegsend | default | from dawnshroud | Z | 124/32/28/28/14/20 | 247 | -38, +80, -42, -35, -55 | 20 | 24 | 1 | dead end / room | 75 |
| warrens | kobold | safe | winding +stair | 75/136/89/71/120/31/95/115 | 733 | +89, -90, -91, -90, -52, -38, +93 | 43 | 26 | 34 | fork / fork | 155 |
| necropolis | dragon | safe | room | - | - | - | - | - | - | - | 696 |
| inktuta | default | safe | Z | 348/209/53 | 610 | -91, +84 | 60 | 40 | 0 | dead end / fork | 213 |
| txevu | default | safe | straight | 38/160 | 198 | -34 | 20 | 23 | 0 | dead end / fork | 95 |
| ikkinz | default | safe | L | 70/38 | 108 | -84 | 28 | 21 | 0 | door / room | 225 |
| tacvi | default | safe | room | - | - | - | - | - | - | - | 103 |
| qvic | default | from txevu | straight | 109 | 109 | - | 39 | 160 | 5 | dead end / room | 108 |
| anguish | default | safe | straight | 121 | 121 | - | 52 | 96 | 4 | dead end / room | 340 |
| dranikcatacombsa | default | safe | Z | 65/244/199 | 509 | +63, -90 | 35 | 37 | 4 | door / room | 139 |
| frostcrypt | default | safe | room | - | - | - | - | - | - | - | 85 |
| dragoncrypt | dragon | safe | straight | 313 | 313 | - | 55 | 49 | 0 | dead end / room | 403 |

### What wasn't measured, and how far to trust it

- **Kaesora** is not measured. Its safe point stands on the zone-in temple's floor (96 u, 6 u
  under it), but that floor is a piece of its own too small to snap to (under 60 raster cells).
- **Nurga and Uqua** are not in this install.
- **Three readings are "none"**: the passage the player lands in reaches no room on the same
  walkable piece. Kedge Keep is underwater, and its floors are swum, not walked. Permafrost's
  40 u entry halls lead on to no floor 80 u wide. The Qeynos catacombs' sewer arrival is a
  passage that meets no room. They count in the shares as "none", not as a shape.
- **The safe points were never checked by eye in the client.** The arrivals are the database's.
  Every zone's arrivals landed nearer the floor with the server's x and y swapped onto the mesh,
  the four `.eqg` zones included. For the `.s3d` zones that is the known WLD frame; for the
  `.eqg` ones it is only the better of the two frames.
- **Lengths read short by up to half the first room's width.** The room's edge is where the
  chamber split grows it back out (20 to 40 u into the passage).
- **The shape depends on the turn threshold**, so both are given (45 and 60 degrees). The
  outline below uses the turned shapes, not the exact split between them.
- **Plots** (`--plots`) were read for Befallen, Blackburrow, Permafrost, Chardok, Charasis,
  Karnor, Mistmoore, Unrest, Kael, Sebilis and Crushbone. The rest are numbers only.

## How the layout should place one

For task 2: [`generators/layout.py`](../../../../../generators/layout.py), with
[`generators/geometry.py`](../../../../../generators/geometry.py) only for the end wall.

**1. When.** Last in `LayoutGenerator.generate`, after the hidden walls. Today the safe point is
set in the entrance room there (`spec.safe_point = (e.center_x, e.center_y, e.floor_z + 5.0)`).
The entryway takes its own salted rng (`f"{seed}:entry"`), so no earlier draw moves, and gating,
shafts, drops and hidden walls never see the new corridor.

**2. Shape.** Z or L, half and half. Stock's Z and L counts are about even, 9 to 6 or 8 to 11 by
the threshold. Straight, U and winding are not drawn. Requirement 2 names Z and L, and stock's
straight ones are mostly short stubs (Befallen 56 u, Upper Guk 25 u). Straight as a third
option is follow-up 2.

**3. Size**, by H of the entrance room's race (`self._race_of(rooms[entrance])`, which is the
zone's race when it isn't raced):

- **Width and height:** the race's corridor (`semantics.corridor_size`: 3 H wide, 2.5 H high).
  3 H sits between stock's p25 and p50 width (2.9 and 3.6 H). Stock's headroom is a little more
  (p50 3.1 H), which is follow-up 3.
- **Total length:** drawn in 20 to 45 H (stock p25 is 20 H, p50 31 H). That is 120 to 270 u for
  a 6 u race.
- **A Z's legs:** two stubs of 3 to 7 H each, and a jog of 6 to 10 H, at least one corridor width
  plus 1 u. A narrower jog falls under `plan_route`'s straight slack (`max(2, hw/2)`) and builds
  straight.
- **An L's legs:** two of 7 to 23 H, out of the wall first.
- **Level.** The floor is the entrance room's; 26 of 34 stock passages are level. A stair
  entryway is follow-up 4.

**4. Where.** Try the entrance room's walls with no opening yet (not in `open_walls`), the one
facing away from the layout's centre first. Keep the first wall and shape whose whole route
footprint (`routing.route_footprint`) clears every room and corridor by the corridor clearance
that `edits._join_fits` uses, and stays inside the envelope. Mirror the L (or flip the Z's jog)
before trying the next wall. If none fits, the build keeps today's safe point in the room, and
the sweep counts those builds.

**5. Route** through `add_corridor`'s Z and L routes:

- **Z:** a `CorridorSpec` from the opening on the entrance wall to the dead end, with
  `from_room` set and `to_room=""`. `routing.corridor_route` then takes its no-rooms branch:
  both exits run along the dominant delta, and `plan_route` builds the Z when the jog is off
  axis (the stubs' run along the exit axis must be longer than the jog). It is a Z unchanged.
- **L:** `corridor_route` can't make one from two rooms. `exit_axis_x` gives both ends the same
  axis (the separation test is symmetric), so a room pair is only ever straight or Z. An L needs
  its dead end's exit axis stated. Add a field to `CorridorSpec`, for example
  `entry: str = ""` (`"z"` or `"l"`, in the JSON only when set). When it is `"l"`,
  `corridor_route` calls `plan_route(..., exit_from_x=<the wall's axis>,
  exit_to_x=not that)`. The same field marks the corridor as the entryway for everything below.
- **The dead end** is the one new geometry piece: an end wall across the last leg (wall
  material, floor to ceiling), so the passage is closed behind the player. A corridor today ends
  open into a room. Stock's zone-in end is a dead end in 30 of 34: 16 blind, 14 with the zone
  line in it.

**6. Safe point and zone line.**

- **The safe point** goes on the last leg's centreline, about 15% of the length from the end
  wall (stock lands 23% along, p25 11%), and at least 2 H from that wall. Its z stays the floor
  plus 5, as now.
- **A zone line**, where one is written, is a `RegionSpec(kind="zoneline")` that fills the dead
  end behind the safe point: corridor wide, 2 H deep, floor to ceiling, against the end wall.
  It never lies between the safe point and the room.

**7. Pacing and the room graph.**

- **The entryway is not a room.** The entrance stays depth 0 and keeps the entrance role.
- **The passes that read `spec.corridors` as room-graph edges skip it**, by its `entry` field:
  `corridor_depths`, `gate_tree`, `hidden_candidates`, the drop choice and the room records.
  Nothing new goes into `spec.rooms`, so room counts and room records don't move.
- **The `.zone.json` sidecar** gets an `entryway` entry: shape, legs, length, width and the
  wall it leaves by. Pacing stays advisory and never touches the geometry.

**8. Proof** (task 2's card):

- graph moderate, 12 seeds 1 to 40, and raced seeds 2001 to 2010;
- the entryways counted by shape;
- every build walk-gated on the first try, as before;
- the safe point in the passage, and reached to every room by the walk from it
  (`sweep_connectivity`'s "unreachable from the safe point").
