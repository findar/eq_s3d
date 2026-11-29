# S-27 Random room placement — acceptance

The manual 3D pass for [step 27](../pillars/P-7-engaging/slices/S-27-random-placement/tasks.md). Walk the [shared checklist](README.md#shared-checklist) first. Moved from the single `docs/ACCEPTANCE.md` in project-docs task 4; the text is unchanged.

## Step 27 — Random room placement

> Roadmap step 27 (`zone-generator-random-placement`). At the step 26 look the user asked that
> generated rooms "end up randomly positioned and connected". The plan was to take every Graph
> zone off the lattice. Task 1 tried that for built and hewn dungeons, but no setting kept both
> stock wall runs and hall length, and the user chose to keep built zones on the grid (archive
> decision 2). So two kinds of zone leave the lattice: **cave** Graph dungeons, as since step 26,
> now salted by the build's own seed, and **outdoor dungeons** (Envelope builds). An outdoor
> dungeon's grid score drops from about 0.22 to about 0.09, and its doors are closer together. The
> room nearest the way in is still the entrance room. Every other Graph dungeon (fortress, temple,
> tomb, warren and the rest), classic layouts, cities and wilderness keep their room layout. The
> grown graph doesn't change: the same rooms, the same edges, the same Levels and stairs. (A big
> plan that now fits on a different try is the exception; see case d.) Along the way the step
> fixed these:
> - Decor reads the corridor's wall stubs at a door's edges, and a ceiling Prop's whole plan stays
>   inside its room (task 1).
> - Wall decor checks its whole edge across an outline bend, and a corridor's context counts only
>   the rooms on its own Level (task 3).
> - The outdoor ground raster reads each pixel's own face past the tunnel notch, and a POI keeps a
>   gate sample between a Prop and a wall (task 4).
> - A 30-room outdoor dungeon draws in under a minute again (task 8).
>
> Restart the Server on the merged code first (with `EQ_PATH` pointing at the RoF2 install) and
> check no stale-code banner shows. Then walk the cases in the viewer (http://localhost:5180/).

Build each case in Controls with the seed shown. Cases a, f, w and k use Size **medium** and Decor
**Normal**. The others leave Size and Decor at their defaults (medium, Normal) unless the row says
otherwise. Every case was built through the Server's `/api/generate` (rule planner, no API key,
`EQ_PATH` set) on master `c1dcfb2`. Every build passed the gate and the Format_Checker on the
first build with its seed kept. None was Quality_Degraded, and no seed had to be swapped. The
"before" builds ran the same requests on the code from before the step (`b77d5a9`) on its own
Server. In Y.5, "before the fix" for cases s and p is the gate sweep's own build (no retry),
rerun for this section on `7e5f41d` (task 3 merged, before task 4's fixes). For cases b and u it
is the suite failure recorded in task 3's commit 9208d2b, not rebuilt here. The grid score is `scripts/grid_score.py`'s: the share of
room-centre pairs whose x or y agree within 10 u. Rooms scattered at random score 0.06 to 0.09.

| Case | Zone | Settings | Seed |
|---|---|---|---|
| a | Dungeon | Layout **Graph**, Rooms 12, Theme **Cave**, Verticality **Moderate** (step 26's case a1) | 731402518 |
| o | Outdoor dungeon | Layout **Graph**, Rooms 14, Verticality **Moderate**, no theme | 731402518 |
| t | Outdoor dungeon | Layout **Graph**, Rooms 14, Theme **Temple**, Verticality **Dramatic** | 731402518 |
| f | Dungeon | Layout **Graph**, Rooms 16, Theme **Fortress**, Walls **Built**, Verticality **Moderate** (step 26's case d1); also with Decor **None** | 731402518 |
| w | Dungeon | Layout **Graph**, Rooms 12, Theme **Warren**, Verticality **Moderate** (step 26's case c1); also Rooms 20 at seed 13 | 731402518, 13 |
| k | Dungeon | Layout **Classic**, Rooms 12, Theme **Fortress**, Verticality **Moderate**; also with Decor **None** | 731402518 |
| c | City | defaults | 731402518 |
| b | Outdoor dungeon | Rooms 5, everything else default (the decor suite's pinned build) | 2 |
| u | Outdoor dungeon | Rooms 8, Size **small** (the `outdoor_cave` room recording) | 114 |
| s | Outdoor dungeon | Layout **Graph**, Rooms 17, Verticality **Dramatic** | 1139996531 |
| p | Outdoor dungeon | Layout **Graph**, Rooms 26, Verticality **Dramatic** | 1801994134 |
| d | Outdoor dungeon | Layout **Graph**, Rooms 30, Theme **Corrupted Sanctum**, Verticality **Flat** | 1078956947 |

### Y.1 — A cave, salted by its own seed

Case a. The same 12 rooms and 13 corridors join the same rooms as before. 11 rooms are on Level 0
and room_8 is on Level 1, reached by the stair `corr_10` (room_5 → room_8, 102 u up). Before, the
cave's offsets used a salt shared by every build. Now the build's seed draws them (Requirement 5),
so every centre moves. The before column is step 26's X.7.1 "Now, Winding 0 and 1" layout, built
again here with the same centres.

| Room | Before (`b77d5a9`) | Now |
|---|---|---|
| room_0 (entrance) | (8.3, −1.8) | (22.8, 2.1) |
| room_1 | (181.1, −20.9) | (215.8, −5.8) |
| room_2 | (−14.8, 172.8) | (−133.4, 21.4) |
| room_3 | (−25.3, −200.6) | (24.8, −177.0) |
| room_4 (climax) | (158.7, −235.2) | (196.8, −209.6) |
| room_5 | (369.9, −39.9) | (196.8, 186.9) |
| room_6 | (−218.9, −168.0) | (−184.9, −223.8) |
| room_7 | (−48.4, −370.6) | (0.3, −347.8) |
| room_8 (Level 1) | (403.0, −39.9) | (230.0, 186.9) |
| room_9 | (−392.9, −156.3) | (−368.6, −223.1) |
| room_10 | (−238.5, 22.4) | (−173.7, −395.4) |
| room_11 | (−425.6, 3.8) | (−345.7, −416.0) |

Grid score **0.076** now (5 of 66 pairs), 0.030 before (2 pairs). It is one new random draw, not
a trend: over seeds 2000–2039 the cave's mean is 0.065 (0.066 before; task 1). The 5 pairs:
room_5 / room_8 (the stacked stair pair, never offset), room_0 / room_1 and room_6 / room_9 in y,
and room_0 / room_3 and room_4 / room_5 in x, each of those four at least 179 u apart. The rooms now span
599 × 603 u (829 × 543 before). The median corridor is 121.0 u door to door at both. 10,820
vertices (10,800 before).

- [ ] **[MUST] Still a cave off the grid** — Case a: look at the map and fly over the cave. No three
      rooms should line up. room_5 and room_8 share a row at y 186.9, as a stacked pair always
      does. Say whether it still reads as chambers placed by hand. Not looked at in the 3D
      viewer for this section.
- [ ] **[MUST] The stair and the Level** — Case a: walk room_5 → `corr_10` → room_8 (102 u up).
      The stair should land flush in both rooms. Not looked at in the 3D viewer for this section.

### Y.2 — Outdoor dungeons off the lattice

Cases o and t. Each keeps its 14 rooms, its 15 edges between the same rooms, its Levels and its
stairs. Only the positions inside the hill change. The Tunnel still comes in on the entrance
room's wall from the way in, and that room is still the nearest top-Level room to the mouth.

**Case o** (no theme, Moderate). room_2, room_5 (climax) and room_11 are on Level −1, reached by
two stairs, `corr_1` (room_1 → room_2) and `corr_8` (room_8 → room_11), each 102 u down.

| Room | Before (`b77d5a9`) | Now |
|---|---|---|
| room_0 (entrance) | (−79.8, −148.1) | (−160.1, −141.2) |
| room_1 | (−69.3, −29.8) | (−125.9, −29.6) |
| room_2 (Level −1) | (−109.6, −29.8) | (−166.2, −29.6) |
| room_3 | (70.3, −32.8) | (−166.8, 82.8) |
| room_4 | (−58.2, 95.8) | (−20.2, −38.8) |
| room_5 (Level −1, climax) | (−240.4, −29.8) | (−118.6, 108.5) |
| room_6 | (70.9, 105.8) | (−2.0, 106.5) |
| room_7 | (64.9, 226.7) | (34.5, 227.1) |
| room_8 | (208.0, 116.8) | (117.5, 54.7) |
| room_9 | (80.0, 341.0) | (3.3, 333.4) |
| room_10 | (−64.9, 228.7) | (154.8, 206.4) |
| room_11 (Level −1) | (208.0, 76.9) | (154.2, 54.7) |
| room_12 | (4.4, 355.5) | (96.3, 363.2) |
| room_13 | (−84.3, 347.1) | (199.0, 326.0) |

Grid score **0.132** now (12 of 91 pairs), **0.209** before (19). This seed sits above the
outdoor mean, which is 0.090 over seeds 2000–2039 (0.221 before; task 8). Two of its 12 pairs
are the stair pairs (room_1 / room_2 and room_8 / room_11), which are never offset. The other
ten agree by chance, 106 to 227 u apart. Before, a row of four ran at y −30 to −33
(room_1, room_2, room_3, room_5) and a column of four at x 65 to 80 (room_3, room_6, room_7, room_9). The
entrance is room_0 now and before. The Tunnel's mouth is at (−160.0, −220.0) on its S wall (it was
at (−80.0, −220.0)), 79 u from its centre. The next-nearest top-Level room is room_1, at 193 u.
The median corridor is **48.7 u** door to door (65.2 before). `corr_13` (room_3 → room_6) is now a
Bridge over room_5; before, no corridor bridged. 15,141 vertices (14,449 before).

**Case t** (Temple, Dramatic). room_7 and room_11 (climax) are on Level −1. The stair `corr_5`
(room_7 → room_4) runs 102 u up.

| Room | Before (`b77d5a9`) | Now |
|---|---|---|
| room_0 (entrance) | (149.7, −79.9) | (−73.2, −138.6) |
| room_1 | (146.6, 52.4) | (−131.8, −11.2) |
| room_2 | (274.2, 55.6) | (−269.9, 1.1) |
| room_3 | (145.9, 169.9) | (−159.3, 122.0) |
| room_4 | (−10.6, 58.1) | (12.9, 50.9) |
| room_5 | (145.9, 273.2) | (−186.6, 237.9) |
| room_6 | (−163.3, 61.4) | (135.5, 101.2) |
| room_7 (Level −1) | (−10.6, 13.3) | (15.4, 6.2) |
| room_8 | (−25.1, 201.5) | (−0.3, 202.1) |
| room_9 | (−167.6, −48.8) | (240.2, 73.5) |
| room_10 | (−172.6, 200.1) | (146.0, 234.8) |
| room_11 (Level −1, climax) | (−130.5, 13.3) | (141.0, 60.5) |
| room_12 | (−25.5, 325.8) | (−12.5, 324.5) |
| room_13 | (−155.6, 327.8) | (142.7, 359.0) |

Grid score **0.099** now (9 of 91 pairs), **0.231** before (21). Before, rooms stood in a column
at x 146 to 150 (room_0, room_1, room_3, room_5) and rows at y 52 to 61 (room_1, room_2, room_4,
room_6). Now room_6, room_10, room_11 and room_13 stand at x 135.5 to 146.0 (five of the nine pairs),
y 60 to 359. The entrance is room_0 now and before: the mouth at (−80.0, −220.0) on
its S wall, 82 u away. The next-nearest top-Level room is room_1, at 215 u. The median corridor is
**54.5 u** door to door (58.9 before). Before, `corr_0` (room_6 → room_4) bridged room_11; now no
corridor bridges. 12,436 vertices (12,162 before).

- [ ] **[MUST] The grid is gone** — Cases o and t: look at the map and fly over each hill. Before,
      rooms stood in rows and columns (see above). Now only the stair pairs share a line by
      design. In case t, say whether room_6, room_10, room_11 and room_13 (x 135.5 to 146.0)
      read as a column. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] The way in faces the entrance room** — Cases o and t: walk in from the outdoor
      Spawn through the Tunnel. Each time it should open on room_0's S wall, with no other room
      nearer the mouth. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] Stairs and Levels intact** — Case o: walk room_1 → `corr_1` → room_2 and room_8 →
      `corr_8` → room_11 (102 u down each). Case t: walk room_7 → `corr_5` → room_4 (102 u up).
      Each stair should land flush, and no room should poke out of the hill or through another
      Level's room. In case o, cross `corr_13` over room_5 (the climax): the Bridge's floor
      should be whole and room_5's ceiling slot clear. Not looked at in the 3D viewer for this
      section.
- [ ] **[SHOULD] Shorter halls** — Cases o and t: door to door is shorter now (median 48.7 and
      54.5 u, from 65.2 and 58.9), because facing doors run straight and the fit to the hill is
      smaller. Say whether the halls feel too short. Hall length is a later step. Not looked at
      in the 3D viewer for this section.

### Y.3 — Built and warren Graph dungeons keep the lattice

- [ ] **[MUST] Fortress: the same layout** — Case f against `b77d5a9`: the spec is identical,
      zone name aside, with the same 16 rooms, room_0 at (−6.2, −17.7), the climax room_5 at
      (475.0, −17.0), 4 stairs, and grid score **0.158** at both (19 of 120 pairs, on the
      lattice). With Decor **None** every file in the `.eqg` is identical (5 of 5). With Decor
      **Normal** 208 of the 217 files are the same, and the Props differ in room_1 (the
      barracks, redrawn), room_4 (a brazier moved 2.9 u), room_5 and room_7 (a banner moved
      each) and `corr_13` (a torch moved). Building at each commit of the step places those
      moves at task 1's decor fixes (the door stubs, 8ed510d, and the ceiling Prop's plan,
      4a1d27a) and at 9208d2b (wall Props read along their edge, and corridor contexts per
      Level). These are the general fixes Requirement 6 allows. 18,948 vertices at both. In 3D,
      the fortress should look as it did in step 26 (room_5's banner now hangs at (430.6, 21.6)
      and room_7's at (277.2, 345.9)). Not looked at in the 3D viewer for this section.
- [ ] **[MUST] Warrens byte-identical** — Case w against `b77d5a9`, Decor **Normal**: every file is
      identical, 122 of 122 (12 rooms) and 140 of 140 (seed 13, 20 rooms). Grid score 0.288 and
      0.100, the same at both. 9,810 and 21,622 vertices.

### Y.4 — Classic and city

- [ ] **[MUST] City byte-identical** — Case c against `b77d5a9`: every file in the `.eqg` is
      identical, 65 of 65. 456 vertices.
- [ ] **[MUST] Classic fortress: the same layout, decor moved by two fixes** — Case k against
      `b77d5a9`: the spec is identical, zone name aside, with the same 12 rooms (room_7 the
      entrance at (209.6, −92.7), room_6 the climax at (−102.0, −208.8)), and grid score 0.121
      at both. With Decor **None** every file is identical (5 of 5). With Decor **Normal** 87 of
      95 files are the same, and the Props differ in room_7 (the gatehouse: a chain and two
      rocks) and room_8 (the prison cell: a chain, buckets, a torch, rocks). Building at each
      commit places the moves at 4a1d27a (a ceiling Prop's whole plan inside the room) and
      9208d2b. **Requirement 6 says classic
      zones keep their bytes**, and its byte check (`tasks.md`) passes because the pinned
      classic goldens don't hit these rooms. Decide whether a general decor fix may move a
      decorated classic zone, as it may a built Graph one. In 3D, look at room_8's chain at
      (−71.3, 188.5) and room_7's at (190.3, −73.3): each should hang wholly inside its room.
      Not looked at in the 3D viewer for this section.

### Y.5 — The fixes found on the way

- [ ] **[MUST] A banner across an outline bend** — Case b, room_4: a deep room with an outline
      wall (centre (274.9, 49.8), floor −63.0, 110 × 108 u) on Level −1. Before the fix (9b95ac0), the 20.5 u banner stood at the end of a short outline
      wall whose next stretch bends 105°, and 8.6 u of it hung behind the wall
      (`test_banners_show_in_the_glb_in_front_of_their_wall` failed). Decor now reads a wall
      Prop's edges every 1 u, so that spot is refused. room_4's banner hangs at (326.4, 36.2),
      beside the throne at (280.7, 15.6). Grid score 0.200 (2 of 10 pairs; 0.600 before). 7,046
      vertices. In 3D, look at room_4's banner from the room: all of its cloth should be in front
      of the wall, with no corner through the bend. Not looked at in the 3D viewer for this
      section.
- [ ] **[MUST] A corridor under another Level's room** — Case u (the `outdoor_cave` recording),
      `corr_2`: room_5 → room_3 on Level −1, from (74.4, −5.3) to (74.4, 17.7), floor −96.1. It
      runs under room_1 (Level 0, centre (39.0, 52.9), 118 × 120 u, floor 5.9). Room context
      used to drop every corridor cell inside any room's plan box as that room's doorway,
      whatever its Level, so `corr_2` had no floor to dress
      (`test_contexts_are_consistent` failed on the re-recorded corpus). Now only rooms at the
      corridor's heights count. `corr_2` carries no Props in this build, so the fix shows only in
      the context. 10,161 vertices. In 3D, walk room_5 → `corr_2` → room_3 under room_1: one
      continuous floor the whole way. Not looked at in the 3D
      viewer for this section.
- [ ] **[MUST] The shrine altar** — Case s. Before the fix (`7e5f41d`, the gate sweep's build), it
      failed the gate: "bowl: poi_unreached: site0:shrine altar: at (438, 470) is not on reached
      ground". The ground raster mapped each pixel to grid triangle 2q / 2q+1, but the Tunnel's
      notch drops one quad's two triangles. So every pixel past the notch read the quad north
      of it, and the altar's pixel read the bowl's rim (a face 414 u tall). Now each pixel reads
      its own face. The shrine Site stands at (448.8, 457.4), with its altar POI at (437.9,
      469.7, −13.8). It passes (20,236 vertices). Grid score **0.066** (0.206 before). In 3D, walk from the outdoor Spawn to the shrine and stand at the
      altar: open ground, no lip or step. Not looked at in the 3D viewer for this section.
- [ ] **[MUST] The treasure POI by a wall** — Case p, room_24 (centre (435.7, 19.1), 53 × 49 u,
      floor −5.7, Level 0, up the stair `corr_14` from room_21). Before the fix
      (`7e5f41d`, the gate sweep's build), it failed: "room_24: poi_unreached: treasure: the
      treasure POI at (458, -0, -6) is not on reached floor". An urn by the corner POI left a
      1.7 u strip by the wall. That strip read open on decor's cells but shut on the gate's 2 u
      samples. Decor now also reads the room on the gate's own samples. The treasure POI is at
      (458.3, −0.2), with the chest at (447.3, 2.6) and urns at (453.0, 0.2) and (453.0, 4.9).
      It passes (25,358 vertices). Grid score **0.071** (0.154 before). In 3D, walk to room_24's
      treasure corner: you should reach the POI past the urns, with no squeeze against the wall.
      Not looked at in the 3D viewer for this section.
- [ ] **[SHOULD] A 30-room outdoor dungeon builds in good time** — Case d. Through the Server,
      with each build running alone, the whole generate (draw, build and gate) took **72.0 s**
      now and 128.0 s at `b77d5a9`. Task 8 timed the draw alone (quality_sweep's spec): 103 s at
      `b77d5a9`, 367 s after task 3's Envelope jitter (`7e5f41d`), and 44 s now. Over task 4's
      sample of 27–30 room draws, the p95 is 50 s and the max 97 s, against 627 s and 655 s
      before task 8. The zone is Flat, with no stairs. The plan fits a different try now, so the
      graph isn't the one from before: 30 corridors (35 before). Grid score 0.064 (0.099
      before). The entrance is room_18, with the mouth at (340.0, −40.0) on its E wall, 170 u
      away (the next-nearest room is 200 u). 19,515 vertices (16,537 before). Generate it in
      Controls and say whether the wait feels acceptable. Not looked at in the 3D viewer for
      this section.

### First-look fixes (tasks 9–13)

> At the first look (archive decision 4) the user built case a and said the cave "still seems
> roughly on a grid", expecting rooms that can clump and entrances that come in at angles. The
> same look found that room sizes "feel mostly similar". The cause was that each neighbour moved
> only sideways along its N/S/E/W wall, doors were cut square, and every room was one class side
> ±15%, near-square. Task 10 places cave rooms at any bearing, with corridors that meet the wall
> at an angle (caves only, the user's choice). Task 11 draws room sides, aspects and areas from
> stock's spread for every kind of zone, up to 26 H (156 u; 48 u is the floor). Built and warren
> Graph dungeons still keep the lattice, and only caves get angled entries.

The cases below reuse a, f, o and c from the table above, with the same controls and seed
731402518. Every "now" build ran through `/api/generate` on a Server started for this section
(rule planner, no API key, `EQ_PATH` = `F:\everquest_rof2`, master `e741a86`, after task 12).
Each passed the gate and the Format_Checker on its first build (validated, 1 attempt, not
Quality_Degraded, no warnings). The "before" column is `71fbd06`, the merge just before task 10.
It was drawn with `plan_to_spec` on a detached checkout of that commit with the same controls
and seed, not built through a Server. On master, `plan_to_spec` gives the same rooms as the
Server's `.spec.json` in all four cases, and the before cave and fortress match Y.1's and Y.3's
"now" layouts. The measures are `scripts/grid_score.py`'s `spec_shape` (task 9):

- **Bearing**: each corridor's centre-to-centre bearing, as its offset from the nearest axis
  (0–45°). "ax10" is the share within 10° of an axis. Stock caves have 0.28, and about 0.33 of
  their edges are 30–45° off.
- **Nearest neighbour**: each room's nearest other centre, in 3D. The spread is given as its CV
  and as min/median/max over the zone's median room side. Stock caves have CV 0.38 and a min of 0.63.
- **Entry angle**: the angle between a corridor's first leg and its wall's outward normal, at
  both ends (0° is square).
- **Size**: the side is √(w·d), and the zone's median side is also given in H (6 u). The area CV
  and max/min are per zone. The aspect is long/short. Stock has an area CV of 0.8–0.95, a
  max/min of 9–16, and an aspect p50 of about 1.25 with 0.25–0.30 of rooms over 1.5.

| Case | Build (now) | Gate | Vertices | Time |
|---|---|---|---|---|
| a, cave | `gen_1795604008_9f8d04` | passes, 1 attempt, format passed | 10,787 | 9.2 s |
| f, fortress | `gen_1795604018_5b92e7` | passes, 1 attempt, format passed | 20,886 | 13.2 s |
| o, outdoor dungeon | `gen_1795604031_d2282e` | passes, 1 attempt, format passed | 13,614 | 8.7 s |
| c, city | `gen_1795604039_04d038` | passes, 1 attempt, format passed | 632 | 3.3 s |

#### Z.1 — The first-look cave (case a)

Dungeon, Layout **Graph**, Rooms **12**, Theme **Cave**, Verticality **Moderate**, Size
**medium**, Decor **Normal**, seed **731402518**. It has the same 13 corridors between the same
rooms. The stair `corr_10` (room_5 → room_8, 102 u up) is unchanged, and room_8 is still the one
Level 1 room. room_0 is still the entrance and room_4 the climax.

| Room | Before (`71fbd06`) centre, w × d | Now centre, w × d |
|---|---|---|
| room_0 (entrance) | (22.8, 2.1), 59.6 × 65.5 | (28.8, 1.2), 48 × 67 |
| room_1 | (215.8, −5.8), 61.4 × 63.3 | (173.8, −0.4), 64.2 × 48 |
| room_2 | (−133.4, 21.4), 53 × 54.7 | (34.8, 93.0), 48 × 66 |
| room_3 (cavern) | (24.8, −177.0), 79.6 × 94.4 | (−88.6, −118.8), **156 × 98.6** |
| room_4 (climax) | (196.8, −209.6), 99.7 × 104.1 | (80.7, −198.1), 98.4 × 78.2 |
| room_5 | (196.8, 186.9), 74.1 × 67 | (389.8, 87.1), 48 × 81.6 |
| room_6 | (−184.9, −223.8), 68.1 × 63.1 | (−272.1, −361.9), 106.6 × 48 |
| room_7 | (0.3, −347.8), 52.1 × 56.5 | (−210.0, −179.5), 48 × 55.8 |
| room_8 (Level 1) | (230.0, 186.9), 58.5 × 48 | (413.8, 87.1), 48 × 54.4 |
| room_9 | (−368.6, −223.1), 51.9 × 52.9 | (−289.8, −629.5), 48 × 90.2 |
| room_10 | (−173.7, −395.4), 59.9 × 54.1 | (−24.2, −380.1), 48 × 63.4 |
| room_11 | (−345.7, −416.0), 68.3 × 76.1 | (−109.5, −527.1), 48 × 61.3 |

| Measure | Before | Now | Stock caves / task 9 target |
|---|---|---|---|
| Edge bearings within 10° of an axis | **0.85** (11 of 13; max offset 12.6°) | **0.38** (5 of 13) | 0.28 / ≤ 0.35 |
| Edge bearings 30–45° off | 0 | **0.23** (3 of 13: 30°, 37°, 44°) | 0.33 / ≥ 0.25 |
| Nearest-neighbour CV | 0.16 | **0.27** | 0.38 / ≥ 0.30 |
| Nearest neighbour min/med/max ÷ median side | 1.72 / 2.76 / 3.10 | 1.64 / 2.50 / 3.67 | min 0.63 / ≤ 1.0 |
| Nearest neighbour, u | 107–194 (closest: the stair pair) | **93–208** (closest: room_0 / room_2) | |
| Entry angle p50 / p90 / share over 20° | 0° / 0° / 0 | **29.9° / 40.0° / 0.69** | ≥ 15° / ≤ 55° / ≥ 0.30 |
| Median side | 62.4 u (10.4 H) | 56.5 u (9.4 H) | 8.5–15 H |
| Side min / max, max ÷ median | 52.4 / 101.9 u, 1.63 | 51.1 / 124.0 u, **2.20** | 2.35 |
| Area CV, max/min | 0.48, 3.8 | **0.73, 5.9** | 0.80, 8.6 |
| Aspect p50 / max / share over 1.5 | 1.10 / 1.22 / 0 | **1.37 / 2.22 / 0.33** | 1.31 / 1.93 / 0.32 |
| Grid score | 0.076 | 0.076 | |

The task 9 targets are bars over seeds 2000–2039, not for one seed. This seed meets the entry and
aspect bars, and comes close on the bearing ones (0.38 and 0.23). Clumping is the weak spot. The
spread is wider (CV 0.27, rooms 93 to 208 u from their nearest), but the closest pair (room_0 and
room_2, 92.7 u) is still 1.64 median sides apart, against stock's 0.63. Rooms opening straight
into each other remain a follow-up. Nine of the 13 corridors now meet their walls at 25–40°. The
ones still square are `corr_6` (room_2 → room_0), `corr_9` (room_3 → room_7), the stair `corr_10`
(0°) and `corr_5` (6°). room_3 (a 156 × 98.6 cavern, the 26 H cap) now has 5.9× the floor of
room_8 (48 × 54.4). Before, the largest room had 3.8× the floor of the smallest.

- [ ] **[MUST] No longer a grid** — Case a: look at the map, then fly over the cave. Edges
      should run at many bearings, not mostly N/S/E/W. room_5 and room_8 (the stair pair)
      still share y 87.1 by design. Say whether it reads as chambers placed by hand now.
      Not looked at in the 3D viewer for this section.
- [ ] **[MUST] Entrances at an angle** — Case a: walk `corr_3` (room_6 → room_3), `corr_7`
      (room_4 → room_3) and `corr_8` (room_0 → room_3), each about 40° off square, and `corr_0`
      (room_1 → room_4, 32°). Each opening should be cut where the tunnel meets the rock, with no
      sliver of wall across the doorway, no gap beside it and a flush floor at both ends. Also
      walk `corr_5` (room_6 → room_10) and `corr_11` (room_9 → room_11), which carry seams. Not
      looked at in the 3D viewer for this section.
- [ ] **[MUST] Clumped and spread rooms** — Case a: room_0 and room_2 sit 92.7 u apart, while
      room_9 is 208 u from its nearest (room_11). Say whether the cave now has tight clusters and
      open gaps, or whether it should clump harder (stock's closest pairs are much closer).
      Not looked at in the 3D viewer for this section.
- [ ] **[MUST] Small grottos beside a big cavern** — Case a: stand in room_3 (156 × 98.6 u),
      then in room_7 (48 × 55.8) and room_2 (48 × 66). The sizes should read clearly different,
      and room_6 (106.6 × 48) and room_9 (48 × 90.2) should read as long galleries. Not looked at
      in the 3D viewer for this section.
- [ ] **[MUST] Stair and Level intact** — Case a: walk room_5 → `corr_10` → room_8 (102 u up).
      The stair should land flush in both rooms. Not looked at in the 3D viewer for this section.

#### Z.2 — Size variance: a fortress, an outdoor dungeon and a city

These keep their square doors (entry angles 0–7° before and now). Only room sizes and shapes
change, and so does the placement that fits them.

| Case | Median side | Side min–max (max ÷ median) | Area CV | Area max/min | Aspect p50 / max / over 1.5 |
|---|---|---|---|---|---|
| f, before | 78.8 u (13.1 H) | 55.4–118.8 u (1.51) | 0.50 | 4.6 | 1.10 / 1.22 / 0 |
| f, now | 106.0 u (17.7 H) | 51.8–156.0 u (1.47) | **0.62** | **9.1** | 1.29 / 1.77 / 0.31 |
| o, before | 72.3 u (12.0 H) | 55.6–117.5 u (1.63) | 0.48 | 4.5 | 1.08 / 1.24 / 0 |
| o, now | 63.5 u (10.6 H) | 48.1–118.8 u (1.87) | **0.61** | **6.1** | 1.26 / 2.22 / 0.21 |
| c, before | 86.1 u (14.4 H) | 52.3–110.7 u (1.28) | 0.44 | 4.5 | 1.23 / 1.39 / 0 |
| c, now | 96.3 u (16.0 H) | 58.8–146.7 u (1.52) | **0.66** | **6.2** | 1.20 / 1.50 / 0 |

Decision 7's per-kind bars (built and city: area CV ≥ 0.70, max/min ≥ 8; outdoor: ≥ 0.60 and
≥ 6.5) are medians over many seeds. One zone can fall either side. Here the fortress clears
max/min but not CV, the outdoor dungeon clears CV and falls just short on max/min, and the
5-room city is under both.

**Case f** (Dungeon, Layout **Graph**, Rooms **16**, Theme **Fortress**, Walls **Built**,
Verticality **Moderate**, Size medium, Decor Normal). It has the same 17 corridors between the
same rooms and the same 4 stairs: `corr_6` (room_3 → room_2), `corr_8` (room_7 → room_10),
`corr_9` (room_10 → room_9) and `corr_10` (room_8 → room_11), each 102 u. It stays on the lattice
(grid 0.125, 0.158 before; ax10 0.76 at both), but the layout is redrawn around the new sizes:
room_0 (the gatehouse) moves from (−6.2, −17.7) to (776.4, 29.3), and the climax room_5 (the
throne room) from (475.0, −17.0), 120 × 98, to (578.1, 83.7), 156 × 131.7. The biggest rooms
are room_2 (an armory hub) and room_15 (a storeroom), each 156 × 156. The smallest are room_11
(a storeroom, 55.9 × 48), room_13 (a guard post, 48 × 71.2) and room_6 (barracks, 48 × 78.6).
Six of the 16 rooms touch the 156 u cap on one side and four the 48 u floor. The median side
(17.7 H) is above the class's usual 11–13.5 H at this seed.

- [ ] **[MUST] Halls and side rooms** — Case f: walk room_0 → room_1 → room_2 → room_4. Say
      whether the big halls (room_2, room_5, room_15) and the small rooms (room_11, room_13)
      read as a fortress's mix, or whether a 156 × 156 storeroom (room_15) looks wrong for its
      type. Also say whether the fortress as a whole feels too big now. Not looked at in the 3D
      viewer for this section.
- [ ] **[MUST] Doorways flush, stairs intact** — Case f: walk the 4 stairs (`corr_6`, `corr_8`,
      `corr_9`, `corr_10`). Each should land flush, with built walls whole around every door,
      including where a long wall (room_9, 89.3 × 156) or a narrow room (room_10, 80.1 × 48)
      takes a door. Not looked at in the 3D viewer for this section.

**Case o** (Outdoor dungeon, Layout **Graph**, Rooms **14**, Verticality **Moderate**, no
theme). Grid score 0.077 (0.132 before), ax10 0.27 (0.40 before). room_0 is still the entrance,
with the Tunnel's mouth at (−160.0, −180.0) on its S wall. room_2, room_5 (climax) and room_11
are still on Level −1. 14 of the 15 edges are the same. The stair room_1 → room_2 is gone:
room_2 is now reached by `corr_13` from room_3 (90.5 u down), next to `corr_6` (room_8 →
room_11, 102 u down). The biggest room is room_3 (132 × 107), and room_13 (102.3 × 101) is
close behind. The smallest is room_12 (48.2 × 48). room_6 (106.6 × 48) is a long hall, and room_5
(62.1 × 105.6) is a long climax.

- [ ] **[MUST] Big and small under the hill** — Case o: walk in from the outdoor Spawn through
      the Tunnel to room_0, then room_1 → room_3 → `corr_13` → room_2 → room_5. Say whether
      room_3 and room_13 read as big halls and room_12 and room_4 (60.4 × 48) as small ones. No
      room should poke out of the hill or through another Level's room. Not looked at in the 3D
      viewer for this section.
- [ ] **[MUST] Stairs and Levels intact** — Case o: walk `corr_13` (room_3 → room_2, 90.5 u
      down) and `corr_6` (room_8 → room_11, 102 u down). Each should land flush. Not looked at
      in the 3D viewer for this section.

**Case c** (City, defaults: 5 rooms). The layout is redrawn. The hub is now room_3 (156 ×
137.9, the 26 H cap) instead of room_4. The entrance is room_2 (111.6 × 121.2) and the climax
room_4 (87.5 × 105.9). The smallest is room_1, a dead end (48 × 72). `corr_2` (room_1 → room_3)
climbs 19.9 u. 632 vertices (456 at Y.4).

- [ ] **[SHOULD] A city of unequal blocks** — Case c: walk every room. room_3 should read as the
      big central space and room_1 as a small side court. Check that `corr_2`'s 19.9 u climb is a
      walkable ramp that lands flush. Not looked at in the 3D viewer for this section.
