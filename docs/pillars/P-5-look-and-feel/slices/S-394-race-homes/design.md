# Design — S-394 Race homes survey (roadmap step 394)

Drafted at master `f079e010` for [S-394-Req-1](requirements.md#s-394-req-1). Task 1 fills in the measures and the proposal; the user picks ([task 3](tasks.md)).

## Attributes to measure

The user's list (2026-12-09) and the lead's answer to "are there any further attributes that would be interesting in determining how we define these recipes?". Each is measured per room where the mesh allows it, else from the zone's map or a careful look, saying which.

| Group | Attribute | What it would set |
|---|---|---|
| Shape | Plan shape: blob, long, cut, ell, cross, and compound (dog-bone: two lobes and a neck; ring; T; hall with alcoves; chains of cells) | shape weights per race |
| Shape | Symmetry: none, mirrored, axial (features and doors on the room's axis) | symmetry |
| Shape | Corners: organic, chamfered, square; wall flatness | corner style, wall wobble |
| Shape | Proportions: aspect, open vs long and narrow; the spread of room sizes (one great hall and many cells, or all alike) | proportions, size mix |
| Height | Ceiling height in H, and its profile (low, flat, vaulted, domed, stepped; taller at the centre) | ceiling profile |
| Tools and material | Finish of walls, floors, ceilings; widest span without a support, and supports left standing (rock pillars, timber, arches) | tool tier, span |
| Body | Headroom over body height; ledges, ladders, flooded ways, tall open rooms | movement |
| Planning | Planned (one module, aligned rooms, even ceilings) or grown (mixed sizes, rooms dug into each other) | planned vs grown |
| Society | Cells around a hub, an axial approach to a seat of power, a lone lair | room groups |
| Defence | Bent entries, narrow doors into big rooms, antechambers, raised floors inside a door | entries |
| Doors | Count per room; where (centred on a wall, aligned door to door, anywhere); form (dug arch, squared frame, gate) | doorway form |
| Cut features | Niches, alcoves, sleeping cells, benches, ledges, galleries, terraces, chimneys | features |
| Site | Host rock (rounded soft rock, angular hard rock, blocky fractured, layered); drains, channels, floors sloping to a sump | site |
| Age | Old core better finished than new digs; unfinished ends; a later race's reuse | age |

## Zones

Stock homes of a race, Classic to PoP (`.s3d`, read by `core/wld.py`), each present in `F:\everquest_rof2`: goblin (Runnyeye), orc (Crushbone), dwarf (Kaladim A and B), dark elf (Neriak A to C), ogre (Oggok), giant (Kael Drakkel), froglok and undead (Upper and Lower Guk), gnoll (Splitpaw), kobold (Solusek's Eye), sarnak (Chardok), human or vampire built (Befallen, Mistmoore, Unrest). Task 1 may add or drop zones, saying why.

## Measures

Measured at master `5814ffc8` (task 1). The scripts are in the scratch folder, not the repo:
`F:\Dev Projects\eq_s3d-scratch\s394\race_homes.py` (stock and ours, one code path),
`ours.py` (our builds), `summarize.py` and `tables.py` (these tables); plots of every zone's
rooms by shape are in `plots\` and `plots_ours\` beside them. All runs went through
[`scripts/heavy.py`](../../../../../scripts/heavy.py).

### In short

- **Our races build alike; stock's don't.** Across ten races our rooms are the same size
  (median side 11-15 H), about the same height (3.2-5.2 H) and the same mix of sizes (the
  biggest room 2-4 times the median). Stock's races differ most in **height** (2.3 H in
  Befallen to 7 H in Neriak), in **how mixed the sizes are** (Oggok's and Cazic-Thule's
  biggest rooms are 15-19 times their median room; Splitpaw's and Kael's 4-5 times) and in
  **how square the walls are** (30 % of a goblin's wall lies on the room's grid, 85 % of a
  human's or a dark elf's).
- **Our ceilings are too high for the small races.** Humans: ours 4.8 H, Befallen and Unrest
  2.3 H. Goblins: ours 3.8 H, Runnyeye 2.0 H and Droga 2.7 H. Lizardmen: ours 5.2 H,
  Cazic-Thule 2.6 H. Only the big races (ogre, sarnak, giant) and the city races (dwarf, dark
  elf) build tall.
- **Our fortress races are too tidy, our goblins too square.** Our giant and sarnak rooms are
  89-94 % compact, nearly every wall on the grid. Kael's rooms are 38 % long, Chardok's 29 %
  compound (two wide parts joined), and a fifth to a third of their wall is organic. Our goblin
  walls are 64 % on the grid; Runnyeye's and Droga's 30 %.
- **Our human rooms are more mirrored than stock's.** 86 % of our human rooms mirror about
  both axes; 51 % of Befallen's and Unrest's.
- **Goblin and gnoll draw the very same zone.** They share a body height and the same finish
  and structure bells in [`scales.toml`](../../../../../rules/rooms/scales.toml): for seeds 1
  and 2 every room is identical, for seed 3 eleven of fifteen. Only the clutter differs.
- **Our doors are one width.** Ours are 2.4-3.5 H wide for every race. Stock's run from
  2.7 H (Befallen and Unrest: framed doorways) to 4.7-5.0 H (Runnyeye, Oggok, Chardok: holes as
  wide as the hall).
- **No race cuts its corners at 45 degrees.** No stock race has more of its wall on the
  grid's diagonals than random walls would (about 11 %). The hewn style's corner cut
  ([`hewn.toml`](../../../../../rules/walls/hewn.toml)) is not a race's mark.

### How it was measured

A room is a **chamber** of step 6's floor split
([`dungeon_topology_survey.py`](../../../../../scripts/dungeon_topology_survey.py)): the walked
floor on a 4 u raster; floor wider than 40 u × H / 6 is a room's core, split at necks. New
here, each core is **widened to its walls**: every floor cell a disk of 1.75 H fits over goes to
the nearest core through that floor, so a room keeps its corners and bays, and a hall under
3.5 H wide stays passage. Rooms under 7 H across are left out. H is the race's height from the
client's `racedata.txt` ([step 7 design](../../../P-7-engaging/slices/S-7-dungeon-verticality/design.md),
finding 8); dwarf 4, dark elf 5 and orc 6 are read the same way here.

| Attribute | Measure | How got |
|---|---|---|
| Plan shape | aspect (principal axes); solidity (area over the convex hull); the hull's missing bites; a class: **long** (aspect 2.2 or more), **ell** (one bite over 12 % of the hull), **T/U** (two bites), **cross** (three or more), **compound** (two wide parts joined by a neck under 0.6 of the narrower: dog-bones, crossing halls), else **compact** | mesh |
| Symmetry | the share of a room's cells whose mirror, about its own axes or the grid's, is floor; **mirrored** = both axes of one pair at 0.9 or more | mesh |
| Corners and walls | the room's wall faces: area within 5 degrees of the zone's grid, within 5 degrees of its diagonals, and the rest (**organic**) | mesh |
| Proportions | side = √area, in H; aspect; the biggest room's area over the median room's (**great hall / median**) | mesh |
| Height | headroom to the first ceiling over each floor cell (sky and invisible lids left out), p50 per room in H, for rooms at least half roofed; **domed** = headroom over the room's middle third at least 1.3 times that by its walls; **ceiling spread** = (p90 − p10) / p50 inside a room; **height spread** = the coefficient of variation of room heights in a zone | mesh |
| Span and supports | **clear span** = twice the biggest empty circle on the floor, free-standing solids ([`room_feature_survey.py`](../../../../../scripts/room_feature_survey.py)'s rule) as obstacles; the share of rooms with such a solid | mesh |
| Doors | openings to other rooms (a passage's mouth, or two rooms touching): count, width in H; **centred** = the opening's middle within 0.2 of its wall's middle (random openings: 0.2) | mesh |
| Planning | **rooms into rooms** = the share of a zone's links where two rooms touch with no passage between; height spread and great hall above | mesh |
| Cut features | **alcoves** = passage pieces off one room only, under 40 H² | mesh, weak (below) |
| Floor | relief: p90 − p10 of the floor's height in a room, in H | mesh |
| Host rock | the zone's wall texture names (`rock`, `dirt`, `brick`, `marble`...) | texture names |
| Defence, age, site | not measured: see "Not measured" | — |

**Ours** are measured by the same code on our own builds: each race's home theme
([`themes.toml`](../../../../../rules/topology/themes.toml) `[races]`; no race builds the
default, a fortress), graph layout, 16 rooms, moderate, decor off, seeds 1-3: ten races, 30
builds. The specs agree with the mesh reading: median side 10.4-14.1 H, height 4.0-5.2 H.

### Zones

| Race (H) | Zones | Rooms (roofed) | Note |
|---|---|---|---|
| goblin (6) | Runnyeye, Droga | 18 (17), 124 (124) | Runnyeye's rooms are its 2 H tunnels widening; Droga (Kunark) a big cliff warren |
| orc (6) | Crushbone | 29 (3) | outdoors, a keep on a hill: its shapes count, its heights rest on 3 rooms |
| gnoll (6) | Splitpaw, Blackburrow | 33 (33), 37 (33) | Blackburrow added, the gnolls' second home |
| kobold (5) | Solusek's Eye | 26 (26) | **weak**: both installs (`F:\everquest_rof2`, `F:\EQlegends`) hold a later remake (`gnome_stronghold` textures, 81 % of its wall on the grid), not the classic kobold cave |
| troll (8) | Grobb | 12 (6) | added; not in the RoF2 install, read from `F:\EQlegends` (read only); a swamp town, half open |
| ogre (9) | Oggok | 23 (19) | one great cavern with huts; the huts' insides are under the width |
| froglok (5) | Upper Guk | 30 (30) | |
| froglok, undead hold it (5) | Lower Guk | 29 (29) | kept apart from Upper Guk |
| lizardman (6) | Cazic-Thule | 23 (10) | added (our `lizardman` race); a temple in an open yard |
| sarnak (9) | Chardok | 31 (31) | built halls and cave tunnels, about half each |
| giant (22) | Kael Drakkel | 8 (8) | **weak**: at a giant's width most of the city reads as passage |
| dwarf (4) | Kaladim A and B | 23, 18 | sized for players (6 u) too, so in a dwarf's H its rooms read tall |
| dark elf (5) | Neriak A to C | 35, 29, 34 | a city under a cavern roof: the roof counts as ceiling |
| dwarf (4) | Thurgadin A and B | 43, 13 | step 395, the user's dwarf baseline; Coldain are 4 u (`racedata.txt` race 183); also read at 6 u |
| dark elf (5) | Najena | 42 | step 395, the user's dark elf baseline; also read at 6 u |
| giant, ice (21) | Permafrost | 1 (1) at 21 u; 32 at 6 u, 5 at 12 u | step 395; giants are `GIA` (race 18, 21 u). At a giant's width 86 % of the floor is passage, so it is read at 12 u and 6 u too (Kael likewise) |
| giant, fire (21) | Sol B | 1 (1) at 21 u; 18 at 6 u, 7 at 12 u | step 395; as Permafrost, 92 % passage at 21 u; its east half is a kobold-sized maze |
| human, undead hold it (6) | Befallen, Unrest | 24, 13 (5) | Unrest is a house in a yard |
| vampire (6) | Mistmoore | 27 (9) | a castle in open grounds |

Every race but goblin, gnoll, dwarf, dark elf and human rests on **one zone**: read its row as
one builder's taste, not the race's. No zone was dropped. Kedge, Sol B and Nagafen's lair were
not added: no race builds their rooms (water; one dragon's lair).

### Stock by race: shape and walls

| race | rooms | side (H) | aspect | shape mix | solidity | mirrored | wall on grid | wall organic | great hall / median |
|---|---|---|---|---|---|---|---|---|---|
| goblin (runnyeye, droga) | 142 | 15.1 (9.8-25.4) | 1.7 | compact 0.39 long 0.20 ell 0.13 T/U 0.17 cross 0.04 compound 0.07 | 0.77 | 0.31 | 0.30 | 0.52 | 8.3 |
| orc (crushbone) | 29 | 16.2 (10.5-42.1) | 1.8 | compact 0.45 long 0.28 ell 0.10 T/U 0.07 compound 0.10 | 0.79 | 0.28 | 0.41 | 0.46 | 11.5 |
| gnoll (paw, blackburrow) | 70 | 13.6 (8.7-21.7) | 1.7 | compact 0.40 long 0.16 ell 0.07 T/U 0.23 compound 0.14 | 0.76 | 0.33 | 0.39 | 0.48 | 4.5 |
| kobold (soldunga) | 26 | 13.2 (9.1-19.6) | 1.6 | compact 0.31 long 0.12 ell 0.12 T/U 0.15 compound 0.31 | 0.73 | 0.23 | 0.81 | 0.11 | 2.7 |
| troll (grobb) | 12 | 9.6 (8.1-17.2) | 1.5 | compact 0.75 compound 0.25 | 0.87 | 0.50 | 0.46 | 0.43 | 5.5 |
| ogre (oggok) | 23 | 12.7 (9.1-20.7) | 1.8 | compact 0.26 long 0.22 ell 0.09 T/U 0.22 cross 0.09 compound 0.13 | 0.72 | 0.13 | 0.36 | 0.38 | 15.5 |
| froglok (guktop) | 30 | 13.3 (9.0-21.0) | 1.8 | compact 0.30 long 0.27 ell 0.03 T/U 0.20 cross 0.03 compound 0.17 | 0.68 | 0.27 | 0.65 | 0.21 | 7.9 |
| froglok, undead (gukbottom) | 29 | 12.2 (10.0-18.6) | 1.8 | compact 0.38 long 0.14 ell 0.10 T/U 0.17 cross 0.07 compound 0.14 | 0.72 | 0.28 | 0.68 | 0.21 | 7.6 |
| lizardman (cazicthule) | 23 | 12.9 (9.0-29.6) | 1.4 | compact 0.61 long 0.13 ell 0.22 compound 0.04 | 0.85 | 0.70 | 0.71 | 0.22 | 19.2 |
| sarnak (chardok) | 31 | 11.5 (9.1-15.2) | 1.4 | compact 0.52 long 0.03 ell 0.06 T/U 0.10 compound 0.29 | 0.82 | 0.35 | 0.52 | 0.36 | 5.0 |
| giant (kael) | 8 | 12.4 (10.2-19.8) | 1.6 | compact 0.38 long 0.38 cross 0.12 compound 0.12 | 0.76 | 0.25 | 0.59 | 0.19 | 4.1 |
| dwarf (kaladima, kaladimb) | 41 | 13.7 (9.8-27.3) | 1.5 | compact 0.41 long 0.20 ell 0.10 T/U 0.17 cross 0.02 compound 0.10 | 0.78 | 0.51 | 0.69 | 0.20 | 6.6 |
| dark elf (neriaka, neriakb, neriakc) | 98 | 13.7 (9.3-24.4) | 1.6 | compact 0.40 long 0.22 ell 0.10 T/U 0.15 cross 0.04 compound 0.08 | 0.78 | 0.43 | 0.85 | 0.04 | 8.4 |
| dwarf (thurgadina, thurgadinb) | 56 | 16.7 (10.8-36.8) | 1.5 | compact 0.39 long 0.21 ell 0.12 T/U 0.20 cross 0.07 | 0.77 | 0.43 | 0.76 | 0.06 | 21.1 |
| dwarf at 6 u (thurgadina, thurgadinb) | 37 | 13.9 (8.7-24.6) | 1.5 | compact 0.46 long 0.16 ell 0.03 T/U 0.16 cross 0.05 compound 0.14 | 0.80 | 0.38 | 0.76 | 0.15 | 12.7 |
| dwarf at 6 u (kaladima, kaladimb) | 20 | 14.3 (9.6-21.4) | 1.7 | compact 0.50 ell 0.10 T/U 0.15 compound 0.25 | 0.79 | 0.50 | 0.68 | 0.24 | 3.1 |
| dark elf (najena) | 42 | 12.1 (8.8-17.1) | 1.6 | compact 0.38 long 0.17 ell 0.12 T/U 0.21 cross 0.02 compound 0.10 | 0.76 | 0.40 | 0.47 | 0.13 | 6.8 |
| dark elf at 6 u (najena) | 25 | 11.6 (8.7-17.9) | 1.6 | compact 0.56 long 0.16 ell 0.08 T/U 0.08 compound 0.12 | 0.81 | 0.48 | 0.38 | 0.35 | 4.7 |
| giant at 12 u (kael) | 57 | 13.1 (9.8-22.4) | 1.7 | compact 0.28 long 0.19 ell 0.16 T/U 0.11 cross 0.04 compound 0.23 | 0.77 | 0.21 | 0.73 | 0.11 | 14.7 |
| giant, ice, at 12 u (permafrost) | 5 | 9.2 (8.2-21.5) | 1.3 | compact 0.80 compound 0.20 | 0.87 | 0.60 | 0.44 | 0.44 | 6.2 |
| giant, fire, at 12 u (soldungb) | 7 | 11.4 (9.8-14.0) | 1.6 | compact 0.71 long 0.14 T/U 0.14 | 0.87 | 0.29 | 0.48 | 0.27 | 2.3 |
| giant at 6 u (kael) | 110 | 18.3 (10.0-35.2) | 1.7 | compact 0.45 long 0.27 ell 0.15 T/U 0.09 cross 0.05 | 0.80 | 0.37 | 0.73 | 0.13 | 31.6 |
| giant, ice, at 6 u (permafrost) | 32 | 13.1 (9.5-21.7) | 1.6 | compact 0.34 long 0.09 ell 0.03 T/U 0.19 cross 0.06 compound 0.28 | 0.74 | 0.28 | 0.43 | 0.40 | 15.4 |
| giant, fire, at 6 u (soldungb) | 18 | 14.4 (11.7-25.0) | 1.7 | compact 0.44 long 0.22 ell 0.11 T/U 0.22 | 0.73 | 0.06 | 0.55 | 0.23 | 5.4 |
| human, undead (befallen, unrest) | 37 | 15.1 (10.7-34.8) | 1.6 | compact 0.57 long 0.19 ell 0.05 T/U 0.11 compound 0.08 | 0.84 | 0.51 | 0.85 | 0.04 | 6.9 |
| vampire (mistmoore) | 27 | 17.1 (10.0-25.3) | 2.0 | compact 0.33 long 0.41 ell 0.07 T/U 0.07 compound 0.11 | 0.81 | 0.48 | 0.66 | 0.03 | 3.6 |

Side is the median (p10-p90); the rest are medians or shares over the race's rooms, great hall
the median over its zones.

Rows read **at N u** (step 395) take H = N u, not the race's own height, so their side,
height, door width and span are in N u: Kael and Permafrost read at 6 u say what a player-sized
reader sees; the dwarf and dark elf rows at 6 u are their zones by the player's H (S-395-Req-1).

### Ours by race: shape and walls

| race (theme) | rooms | side (H) | aspect | shape mix | solidity | mirrored | wall on grid | wall organic | great hall / median |
|---|---|---|---|---|---|---|---|---|---|
| human (fortress) | 42 | 11.8 (9.1-20.8) | 1.3 | compact 0.79 long 0.07 ell 0.02 T/U 0.05 compound 0.07 | 0.85 | 0.86 | 0.70 | 0.14 | 4.2 |
| goblin (warren) | 43 | 12.3 (10.0-17.7) | 1.6 | compact 0.51 long 0.19 ell 0.05 T/U 0.09 cross 0.02 compound 0.14 | 0.80 | 0.49 | 0.64 | 0.22 | 2.5 |
| gnoll (warren) | 43 | 12.3 (10.0-17.8) | 1.6 | compact 0.51 long 0.19 ell 0.05 T/U 0.07 cross 0.05 compound 0.14 | 0.80 | 0.49 | 0.64 | 0.22 | 2.5 |
| kobold (warren) | 49 | 13.5 (11.0-18.4) | 1.7 | compact 0.24 long 0.16 ell 0.12 T/U 0.27 cross 0.16 compound 0.04 | 0.67 | 0.27 | 0.58 | 0.28 | 3.3 |
| troll (warren) | 42 | 13.3 (9.9-21.0) | 1.6 | compact 0.33 long 0.12 ell 0.07 T/U 0.12 cross 0.12 compound 0.24 | 0.76 | 0.19 | 0.65 | 0.20 | 2.6 |
| ogre (warren) | 41 | 12.4 (8.7-18.2) | 1.5 | compact 0.61 long 0.07 ell 0.12 T/U 0.15 compound 0.05 | 0.82 | 0.37 | 0.58 | 0.23 | 3.0 |
| froglok (sunken ruin) | 45 | 14.9 (11.6-21.0) | 1.5 | compact 0.49 long 0.22 ell 0.07 T/U 0.18 cross 0.02 compound 0.02 | 0.83 | 0.49 | 0.70 | 0.06 | 2.0 |
| lizardman (temple) | 45 | 13.5 (9.7-21.0) | 1.4 | compact 0.73 long 0.02 ell 0.09 T/U 0.09 compound 0.07 | 0.86 | 0.76 | 0.87 | 0.00 | 3.1 |
| sarnak (fortress) | 46 | 11.3 (8.6-20.8) | 1.6 | compact 0.89 long 0.02 ell 0.07 T/U 0.02 | 0.88 | 0.65 | 0.83 | 0.00 | 4.2 |
| giant (fortress) | 51 | 11.3 (9.0-19.6) | 1.4 | compact 0.94 long 0.06 | 0.91 | 0.67 | 0.97 | 0.01 | 3.5 |

Our shape mix is read off the mesh by the same classes, so an ell or a T here can be a
Voronoi room's ragged edge, not an `ell` drawn by [`outline.py`](../../../../../generators/outline.py)
`SHAPES` (blob, long, cut, ell, cross; the spec doesn't keep which was drawn).

### Stock by race: height and floor

| race | rooms roofed | height (H) | domed | ceiling spread | height spread | floor relief (H) |
|---|---|---|---|---|---|---|
| goblin (runnyeye, droga) | 141 | 2.7 (2.7-8.0) | 0.11 | 0.14 | 0.44 | 0.00 |
| orc (crushbone) | 3 | 2.8 (2.8-4.7) | 0.00 | 0.20 | 0.30 | 1.21 |
| gnoll (paw, blackburrow) | 66 | 5.5 (2.7-13.2) | 0.09 | 0.46 | 0.60 | 0.93 |
| kobold (soldunga) | 26 | 2.4 (2.4-6.8) | 0.23 | 0.65 | 0.56 | 1.20 |
| troll (grobb) | 6 | 3.1 (2.5-4.3) | 0.00 | 0.35 | 0.23 | 0.49 |
| ogre (oggok) | 19 | 4.6 (3.4-5.7) | 0.26 | 0.35 | 0.22 | 0.24 |
| froglok (guktop) | 30 | 3.5 (2.8-6.1) | 0.17 | 0.51 | 0.38 | 0.35 |
| froglok, undead (gukbottom) | 29 | 3.1 (2.8-7.0) | 0.03 | 0.36 | 0.83 | 0.42 |
| lizardman (cazicthule) | 10 | 2.6 (2.0-5.4) | 0.10 | 0.00 | 0.78 | 0.00 |
| sarnak (chardok) | 31 | 4.4 (2.9-10.4) | 0.16 | 0.69 | 0.54 | 0.42 |
| giant (kael) | 8 | 6.5 (5.8-13.4) | 0.25 | 0.47 | 0.39 | 0.06 |
| dwarf (kaladima, kaladimb) | 41 | 6.7 (3.0-12.0) | 0.20 | 0.57 | 0.47 | 0.85 |
| dark elf (neriaka, neriakb, neriakc) | 98 | 7.1 (2.4-16.1) | 0.22 | 0.76 | 0.66 | 0.88 |
| dwarf (thurgadina, thurgadinb) | 56 | 4.8 (2.5-7.5) | 0.23 | 0.42 | 0.61 | 0.38 |
| dwarf at 6 u (thurgadina, thurgadinb) | 37 | 3.3 (1.8-5.0) | 0.14 | 0.48 | 0.56 | 0.25 |
| dwarf at 6 u (kaladima, kaladimb) | 20 | 5.9 (3.1-8.1) | 0.25 | 0.78 | 0.40 | 0.62 |
| dark elf (najena) | 42 | 3.0 (2.8-5.9) | 0.12 | 0.11 | 0.44 | 0.01 |
| dark elf at 6 u (najena) | 25 | 2.8 (2.3-4.6) | 0.04 | 0.24 | 0.44 | 0.10 |
| giant at 12 u (kael) | 57 | 8.9 (5.0-21.8) | 0.27 | 0.60 | 0.56 | 0.31 |
| giant, ice, at 12 u (permafrost) | 5 | 4.7 (2.3-5.0) | 0.40 | 0.25 | 0.32 | 0.00 |
| giant, fire, at 12 u (soldungb) | 7 | 6.8 (4.8-9.5) | 0.29 | 0.89 | 0.33 | 0.54 |
| giant at 6 u (kael) | 110 | 16.7 (10.0-38.3) | 0.21 | 0.43 | 0.58 | 0.28 |
| giant, ice, at 6 u (permafrost) | 31 | 4.7 (2.3-10.6) | 0.16 | 0.26 | 0.64 | 0.00 |
| giant, fire, at 6 u (soldungb) | 18 | 5.1 (3.5-16.4) | 0.17 | 0.70 | 0.66 | 1.33 |
| human, undead (befallen, unrest) | 29 | 2.3 (2.3-3.6) | 0.07 | 0.07 | 0.38 | 0.03 |
| vampire (mistmoore) | 9 | 3.0 (2.1-4.4) | 0.33 | 0.61 | 0.35 | 0.85 |

### Ours by race: height and floor

| race (theme) | rooms roofed | height (H) | domed | ceiling spread | height spread | floor relief (H) |
|---|---|---|---|---|---|---|
| human (fortress) | 42 | 4.8 (3.1-7.1) | 0.19 | 0.30 | 0.38 | 0.07 |
| goblin (warren) | 43 | 3.8 (2.6-8.0) | 0.02 | 0.37 | 0.47 | 0.12 |
| gnoll (warren) | 43 | 3.8 (2.6-7.9) | 0.02 | 0.37 | 0.47 | 0.12 |
| kobold (warren) | 49 | 3.2 (2.5-8.0) | 0.22 | 0.51 | 0.50 | 0.16 |
| troll (warren) | 42 | 3.5 (2.5-8.3) | 0.31 | 0.46 | 0.51 | 0.09 |
| ogre (warren) | 41 | 4.0 (2.8-8.0) | 0.05 | 0.30 | 0.47 | 0.10 |
| froglok (sunken ruin) | 45 | 4.5 (2.5-9.0) | 0.22 | 0.36 | 0.46 | 0.27 |
| lizardman (temple) | 45 | 5.2 (3.2-9.2) | 0.02 | 0.16 | 0.41 | 0.00 |
| sarnak (fortress) | 46 | 4.8 (3.1-10.0) | 0.09 | 0.04 | 0.42 | 0.00 |
| giant (fortress) | 51 | 4.8 (3.0-10.0) | 0.02 | 0.00 | 0.43 | 0.00 |

### Stock by race: doors, links and supports

| race | doors / room | door width (H) | door centred | rooms into rooms | alcoves / room | clear span (H) | with a free solid |
|---|---|---|---|---|---|---|---|
| goblin (runnyeye, droga) | 4 (mean 4.0) | 4.7 | 0.30 | 0.48 | 3.35 | 11.4 (p90 18.0) | 0.10 |
| orc (crushbone) | 5 (mean 5.5) | 3.8 | 0.34 | 0.69 | 3.66 | 12.0 (p90 25.2) | 0.21 |
| gnoll (paw, blackburrow) | 5 (mean 4.5) | 4.1 | 0.30 | 0.64 | 4.10 | 9.9 (p90 14.5) | 0.10 |
| kobold (soldunga) | 3 (mean 3.5) | 3.8 | 0.35 | 0.34 | 2.54 | 8.8 (p90 12.4) | 0.38 |
| troll (grobb) | 3 (mean 3.2) | 4.3 | 0.28 | 0.31 | 5.75 | 8.4 (p90 9.8) | 0.42 |
| ogre (oggok) | 2 (mean 3.2) | 4.7 | 0.37 | 0.33 | 3.13 | 8.4 (p90 13.7) | 0.00 |
| froglok (guktop) | 4 (mean 4.4) | 4.5 | 0.24 | 0.65 | 1.97 | 8.8 (p90 11.8) | 0.13 |
| froglok, undead (gukbottom) | 2 (mean 2.6) | 4.7 | 0.39 | 0.14 | 2.97 | 8.8 (p90 10.1) | 0.10 |
| lizardman (cazicthule) | 3 (mean 3.0) | 3.3 | 0.38 | 0.25 | 2.17 | 10.1 (p90 17.9) | 0.17 |
| sarnak (chardok) | 3 (mean 2.8) | 5.0 | 0.47 | 0.22 | 3.97 | 8.5 (p90 10.1) | 0.19 |
| giant (kael) | 2 (mean 2.2) | 4.0 | 0.17 | 0.00 | 13.50 | 8.2 (p90 11.3) | 0.25 |
| dwarf (kaladima, kaladimb) | 3 (mean 4.1) | 3.2 | 0.39 | 0.57 | 1.56 | 10.7 (p90 17.1) | 0.41 |
| dark elf (neriaka, neriakb, neriakc) | 3 (mean 4.0) | 3.5 | 0.34 | 0.54 | 2.82 | 9.7 (p90 15.0) | 0.34 |
| dwarf (thurgadina, thurgadinb) | 2 (mean 3.3) | 4.1 | 0.38 | 0.58 | 1.30 | 11.8 (p90 24.7) | 0.38 |
| dwarf at 6 u (thurgadina, thurgadinb) | 3 (mean 3.9) | 4.3 | 0.37 | 0.48 | 4.16 | 9.5 (p90 17.6) | 0.41 |
| dwarf at 6 u (kaladima, kaladimb) | 3 (mean 3.0) | 3.3 | 0.39 | 0.22 | 4.35 | 9.6 (p90 12.8) | 0.60 |
| dark elf (najena) | 4 (mean 3.7) | 3.2 | 0.35 | 0.54 | 2.90 | 9.5 (p90 12.1) | 0.17 |
| dark elf at 6 u (najena) | 3 (mean 3.1) | 3.0 | 0.27 | 0.36 | 4.04 | 9.2 (p90 11.5) | 0.16 |
| giant at 12 u (kael) | 5 (mean 5.9) | 4.7 | 0.30 | 0.86 | 5.21 | 9.7 (p90 13.1) | 0.09 |
| giant, ice, at 12 u (permafrost) | 2 (mean 2.6) | 6.3 | 0.38 | 0.00 | 4.80 | 7.9 (p90 13.4) | 0.20 |
| giant, fire, at 12 u (soldungb) | 2 (mean 2.4) | 4.0 | 0.35 | 0.14 | 5.57 | 8.3 (p90 11.6) | 0.43 |
| giant at 6 u (kael) | 3 (mean 3.9) | 5.4 | 0.29 | 0.95 | 4.92 | 13.3 (p90 20.7) | 0.05 |
| giant, ice, at 6 u (permafrost) | 4 (mean 5.0) | 5.5 | 0.35 | 0.62 | 3.81 | 9.4 (p90 15.3) | 0.19 |
| giant, fire, at 6 u (soldungb) | 4 (mean 4.0) | 4.6 | 0.31 | 0.45 | 4.33 | 10.7 (p90 18.8) | 0.39 |
| human, undead (befallen, unrest) | 4 (mean 5.0) | 2.7 | 0.39 | 0.41 | 3.84 | 12.7 (p90 19.5) | 0.32 |
| vampire (mistmoore) | 3 (mean 3.7) | 3.8 | 0.29 | 0.45 | 3.26 | 11.3 (p90 18.5) | 0.26 |

### Ours by race: doors, links and supports

| race (theme) | doors / room | door width (H) | door centred | rooms into rooms | alcoves / room | clear span (H) | with a free solid |
|---|---|---|---|---|---|---|---|
| human (fortress) | 2 (mean 2.9) | 3.3 | 0.48 | 0.25 | 5.00 | 9.4 (p90 15.3) | 0.14 |
| goblin (warren) | 3 (mean 3.5) | 3.5 | 0.36 | 0.24 | 3.88 | 9.8 (p90 14.0) | 0.21 |
| gnoll (warren) | 3 (mean 3.5) | 3.4 | 0.36 | 0.24 | 3.91 | 9.8 (p90 14.0) | 0.21 |
| kobold (warren) | 4 (mean 4.9) | 2.9 | 0.40 | 0.65 | 3.16 | 9.2 (p90 13.8) | 0.59 |
| troll (warren) | 3 (mean 3.7) | 3.2 | 0.39 | 0.65 | 9.50 | 9.5 (p90 14.7) | 0.21 |
| ogre (warren) | 4 (mean 4.0) | 3.2 | 0.41 | 0.36 | 3.51 | 9.3 (p90 13.8) | 0.12 |
| froglok (sunken ruin) | 4 (mean 4.8) | 2.4 | 0.36 | 0.59 | 3.09 | 12.0 (p90 15.3) | 0.33 |
| lizardman (temple) | 2 (mean 3.1) | 3.0 | 0.48 | 0.27 | 4.13 | 10.0 (p90 18.0) | 0.13 |
| sarnak (fortress) | 3 (mean 2.9) | 3.1 | 0.58 | 0.18 | 3.11 | 9.3 (p90 14.4) | 0.04 |
| giant (fortress) | 3 (mean 3.4) | 3.0 | 0.53 | 0.21 | 5.16 | 10.4 (p90 15.6) | 0.04 |

### By race, in words

- **Goblin** (two zones, good). Low (2-2.7 H), flat roofs and floors, half the wall organic,
  few mirrored rooms, doors as wide as the hall (4.7 H). Runnyeye's sizes are even (great hall
  2.7 times the median), Droga's are not (14): one warren of like holes, one cliff city.
  Ours: 3.8 H tall, walls twice as square, sizes even.
- **Orc** (one zone, outdoors). Long rooms (28 %) and rooms opening into rooms (69 % of
  links); floors that slope (1.2 H). Heights rest on three roofed rooms. No orc race is ours.
- **Gnoll** (two zones, good). Like goblins in walls (48 % organic) but taller and more varied
  (5.5 H, Blackburrow's caverns to 13 H), the most T and U rooms (23 %), rooms opening into
  rooms (64 %), sloping floors (0.9 H). Ours: the goblin's zone exactly.
- **Kobold** (one zone, a remake: weak). What's measured is a gnome-built stronghold, square
  (81 % on the grid). Its compound rooms (31 %) and low roofs (2.4 H) may still be the kobold
  dig underneath; don't set kobold values from it.
- **Troll** (one zone, half open: weak). Compact rooms with a few compound ones, half organic,
  3.1 H. Ours: more varied than Grobb.
- **Ogre** (one zone). The least mirrored race (13 %), the most uneven sizes (one great cavern,
  15.5 times the median), tall (4.6 H), domed roofs (26 %), doors as wide as the hall, no
  free-standing supports at all. Ours: sizes even, roofs flat.
- **Froglok** (Upper and Lower Guk). Hewn: two thirds of the wall on the grid, a fifth organic;
  irregular plans (solidity 0.68-0.72, the lowest), many long, T and compound rooms; 3.1-3.5 H.
  Ours: close in walls; 4.5 H, and sizes even (2.0 against 7.6-7.9).
- **Lizardman** (one zone). The most mirrored (70 %), compact and ell rooms, one great temple
  (19 times the median), flat low roofs (2.6 H, on ten rooms). Ours: mirrored, but 5.2 H and
  sizes even.
- **Sarnak** (one zone). Half built, half cave: 36 % organic. Compound rooms (29 %), few long;
  the most centred doors (47 %) and the widest (5.0 H, half the room's side); tall (4.4 H) with
  varied roofs. Ours: a fortress of compact rectangles, no organic wall, flat roofs.
- **Giant** (one zone, 8 rooms: weak). Long halls (38 %) and a crossing hall; 6.5 H; domed
  (25 %); doors off-centre (17 %); no room opens into another. Ours: compact rectangles,
  4.8 H, flat roofs.
- **Dwarf** (two zones, good). Square but not prim: 69 % on the grid, 51 % mirrored; tall in
  a dwarf's H (6.7 H = 27 u, about a human's 4.5 H); varied roofs and floors; the most rooms
  with supports (41 %). Not one of our races.
- **Dark elf** (three zones, good). The squarest walls (85 % on the grid, 4 % organic) but only
  43 % mirrored; the tallest (7.1 H, the cavern roof over the city), with the most varied
  roofs (0.76). Not one of our races.
- **Human** (Befallen, Unrest; Mistmoore for vampires). Square (85 %), half mirrored, compact
  rooms, the lowest and flattest roofs (2.3 H; spread 0.07), the narrowest doors (2.7 H), many
  side pieces (3.8 alcoves a room). Mistmoore: long rooms (41 %) and domed roofs (33 %).
  Ours: twice as tall, more mirrored (86 %).

### Not measured

- **Cut features.** Niches, benches, sleeping cells, galleries and chimneys are mostly under
  the 4 u raster or are placed objects. The alcove count catches only side passages and is
  noisy (Kael's 13.5 is its whole street net read as passage at a giant's width). A look pass
  by eye per zone would do better; not done.
- **Defence.** Bent entries are measured per zone by step 369
  ([entry turns](../../../P-7-engaging/slices/S-369-entry-turns/tasks.md)), not per race here;
  antechambers and raised floors inside doors were not looked for.
- **Site and age.** Host rock is only the texture names: rock and dirt for goblins, gnolls,
  orcs and frogloks (`gukroundrock`, `pawrock`), brick and marble for dwarves, dark elves,
  humans and giants, ogres a cave (`ogcaveint`) with built huts (`ogstructurwalls`). Drains,
  sumps and an old core against new digs were not looked for.
- **Classic or remake.** Two files differ between the two installs (Oggok, Sol A), and Befallen's
  mesh uses only ten textures; which zones were remade since Classic was not checked. The survey
  reads what RoF2 ships.

## Proposal

A **race build profile**: one table per race in a new `rules/races.toml` (or a `[races.<race>]`
layer beside the Scales in [`rules/rooms/`](../../../../../rules/rooms/scales.toml)), read
where a room is drawn, like the Scales' race layer. The values below are the survey's,
rounded; where a race rests on one weak zone the value is marked (w).

### Fields

| # | Field | What it sets | Values from the survey | What it changes | Size | Risk |
|---|---|---|---|---|---|---|
| 1 | `height` | the centre of the race's room height, in H (the band stays [2.5 H, 10 H]) | human 2.5, goblin 2.5, kobold 2.5 (w), lizardman 2.6, troll 3.1 (w), froglok 3.3, orc 3 (w), ogre 4.6, sarnak 4.4, giant 6.5 (w), dwarf 6.7, dark elf 7 | the class position in [`semantics.py`](../../../../../generators/semantics.py) (`CLASS_POSITION`, `ROOM_HEIGHT_BAND`) per race | S | Low-medium: Level heights and stair runs follow room height; lower rooms crowd the camera and decor (step 382's low roofs) |
| 2 | `size_mix` | how uneven a zone's room sizes are: the great hall over the median | ogre 15, lizardman 19, orc 11 (w), dark elf 8, froglok 8, goblin 3-14, human 7, dwarf 7, troll 5.5 (w), gnoll 4.5, sarnak 5, giant 4 (w), kobold 3 (w) | size class weights per race: a few huge, many small ([`ai/rule_planner.py`](../../../../../ai/rule_planner.py) and the layout's size draw) | M | Medium: a huge room is placed first and pushes the layout; the gate's room bands hold |
| 3 | `shapes` | shape weights by race, multiplying the wall style's per-kind weights | goblin compact 4, long 2, ell 1.5, T 1.5; gnoll compact 4, long 1.5, T 2.5, compound 1.5; ogre compact 2.5, long 2, T 2, cross 1, compound 1.5; froglok compact 3.5, long 2, T 2, compound 1.5; lizardman compact 6, long 1.5, ell 2; sarnak compact 5, T 1, compound 3; giant compact 4, long 4, cross 1, compound 1 (w); dwarf and dark elf compact 4, long 2, ell 1, T 1.5, compound 1; human compact 5.5, long 2, T 1, compound 1 | [`outline.py`](../../../../../generators/outline.py): `SHAPES` gains a T (two bites) and a compound (dog-bone: two lobes and a neck); [`wall_styles.py`](../../../../../generators/wall_styles.py) multiplies in the race's weights | M (weights), L (dog-bone: a new Cell grower, door placement, the corner and lip checks) | Medium-high for the new shapes: steps 383-388 fixed many door and notch cases on today's five |
| 4 | `mirrored` | the chance a room is drawn mirror-symmetric, doors on its axis | lizardman 0.7, human 0.5, dwarf 0.5, troll 0.5 (w), dark elf 0.45, sarnak 0.35, gnoll 0.3, goblin 0.3, orc 0.3, froglok 0.3, giant 0.25 (w), kobold 0.25 (w), ogre 0.15 | `outline.py` grows half a room and mirrors it; the layout puts the doors on its axis | L | Medium: wander and notches must mirror too; doors on the axis clash with step 391's door places |
| 5 | `finish` | re-peak the race's finish bell to its wall-on-grid share (no new field) | goblin 2, gnoll 3, orc 3, ogre 3, troll 3, sarnak 5 (both halves), giant 6, froglok 5, lizardman 7, dwarf 7, dark elf 9, human 9 | [`scales.toml`](../../../../../rules/rooms/scales.toml) `[races]` | S | Low: rule data; our goblin warrens also read 64 % on the grid against 30-41 % for the stock cave races, which may be the rough style's wobble rather than the finish (a follow-up) |
| 6 | `door_width` | a doorway's width in H | human 2.7, dwarf 3.2, lizardman 3.3, dark elf 3.5, orc, kobold and vampire 3.8, giant 4, gnoll 4.1, troll 4.3, froglok 4.5, goblin 4.7, ogre 4.7, sarnak 5 | the door's width at a room ([`layout.py`](../../../../../generators/layout.py) door cut; corridors keep `CORRIDOR_WIDTH_H`) | M | Medium: door collars, lips and the dug mouths of step 392 meet at the door |
| 7 | `door_centred` | the chance a door sits mid-wall | sarnak 0.47, human 0.39, dwarf 0.39, lizardman 0.38, ogre 0.37, dark elf 0.34, goblin 0.30, gnoll 0.30, froglok 0.24, giant 0.17 (w) | `_wall_point` in `layout.py`, after step 391 | S-M | Low: step 391 already keeps doors off corners |
| 8 | `adjoin` | the share of links where two rooms open straight into each other | orc 0.69 (w), gnoll 0.64, froglok 0.65 (upper), dwarf 0.57, dark elf 0.54, goblin 0.48, human 0.41, ogre 0.33, troll 0.31 (w), lizardman 0.25, sarnak 0.22, giant 0 (w) | the same `adjoin` link as [step 390's proposal 7](../../../P-7-engaging/slices/S-390-layout-review/design.md#proposals-ranked), weighted by race | M | Medium: as step 390 says, routing and the corridor gate; one Level per adjoin |
| 9 | `ceiling` | the roof's profile: flat, varied, domed | flat: human, goblin, lizardman; varied (spread 0.5-0.8): dark elf, sarnak, dwarf, froglok, gnoll; domed (a quarter of rooms or more): ogre, giant (w), vampire | the style's `ceiling_spread` per race, and a new centre lift (a dome) in the room's relief (`Outline.drop`) | M | Medium: stalactites (step 366) and low-roof decor read the roof |
| 10 | `floor_relief` | how much a room's floor rolls, in H | orc 1.2 (w), gnoll 0.9, dwarf 0.85, dark elf 0.9, vampire 0.85, froglok 0.4, sarnak 0.4, troll 0.5 (w), ogre 0.25, human 0, goblin 0, lizardman 0 | the style's `floor_relief_h` per race | S | Medium: walkability; stock's relief is often stairs and daises, not a roll |

Fields left out on purpose: **side** (every race's median room is 12-17 H, ours 11-15: the
bands hold), **corner cuts at 45 degrees** (no race shows them), **span** (every race's clear
span is 8-13 H, ours 9-12) and **supports** (a free-standing solid in 10-42 % of stock rooms,
ours 4-59 %: a Feature matter, not the race's shape).

### Also found

- **Four stock races have no row of ours:** dwarf, dark elf, orc, and a human builder (ours is
  the default, a fortress). Each needs a [`RACE_HEIGHT`](../../../../../generators/semantics.py)
  row, a [`VALID_DUNGEON_RACES`](../../../../../ai/schema.py) entry, a home theme and Scales.
- **Goblin and gnoll are one profile today.** Fields 1, 2 and 6 would part them (gnolls
  taller, more varied, rooms into rooms).

### Size and order

The lead's suggested order, top down: 1 and 5 first (rule data and one band: the biggest look
change for the least risk), then 2 and 7, then 6 and 9, then 8 with step 390's `adjoin`; 3's
weights early but its dog-bone and T shapes, and 4's mirroring, last (each a new outline
grower, after the layout steps). 10 only after a walk check.

### Open questions for the user

1. **Lower rooms.** Bring our ceilings down to stock's (humans and goblins 2.3-2.7 H, about
   15 u)? That is a big change in feel, and the camera and decor have less room.
2. **Which fields first?** The lead's guess: height, finish, size mix, door places.
3. **New races.** Add dwarf, dark elf, orc and a human builder as races of their own?
4. **A dwarf's H.** Kaladim and Neriak are sized for 6 u players: at a dwarf's 4 u its rooms
   read 6.7 H. Size the player-city races by the player (6 u), or by their own H?
5. **Weak rows.** Kobold (Sol A is a remake), giant (Kael's 8 rooms), troll and orc (half
   open) rest on thin ground. Keep today's values for those, borrow from a neighbour (kobold
   from goblin), or set them by judgement?
6. **Mirroring.** Per room (a chance) or per zone (a human keep all mirrored)?
7. **Dog-bones and Ts.** Worth new outline shapes (L size), or first see how far weights over
   today's five go?
8. **A look pass.** Niches, benches, cells, antechambers, drains and an old core against new
   digs are not in the mesh numbers. Worth a by-eye pass over these zones in the client?

## Answers so far (2026-12-09)

The user's answers are in [task 3](cards/03-pick.md)'s Result. What they settle:

- **Height (field 1):** part way to stock, about 3 H, then a look. **Order (Q2):** as proposed.
- **Baselines (Q3, Q5):** dwarf from Thurgadin; dark elf from Najena (Neriak for colours and
  features only); orc set between goblin and dwarf; kobold from the warren races; giant from Kael
  with Permafrost (ice giants) and Sol B (fire giants); troll from ogre. **City races' H (Q4):**
  build both and compare.
- **Mirroring (field 4) is dropped as a race field.** Symmetry follows from the shape template
  (a throne's axis is symmetric, an ell is not), from finish (a rough wall's wander breaks it, a
  built one keeps it: stock's symmetric share tracks its wall-on-grid share) and from axis
  placement (field 7 for doors, the room type's layout recipe for features). Re-measured by race
  after stages B and C below; brought back only if a gap stays.
- **Shapes (Q7): shape first, doors from the shape, one contract for every shape.** Today a room's
  doors are fixed on its Box before its Outline exists, every Throat runs to a Core at the Box's
  centre, and `WallStyle.pick_shape` reads only the room's kind. That holds for five fat, centred
  shapes; a dog-bone's centre is its neck, a ring's is rock, and a door beside a T's missing
  corner reaches its room by a stub across empty Box (the lip, sliver and boxy-door family of
  steps 383-391). Instead:

  | Stage | What | Size |
  |---|---|---|
  | A | A shape contract and its property test over today's five: walkable, every door reaches the main floor, no lips or slivers, narrowest part at least corridor width plus clearance, floor at least its share of the Box | S-M |
  | B | Today's five as data: a template (a union of parts with minimum widths in H) that the wall style's Cells grow to fill, so finish still makes the wall | M |
  | C | The **room type picks the shape** from its template candidates (throne: an axis and an apse; barracks: a hall with alcoves; arena: an oval or ring; vault: compact; a passage room between two halls: a dog-bone); the template is turned or mirrored so its ports face its links; doors sit on ports; the type's next candidate only when no turn serves the links, and a type that can't hold its links is a signal to the graph rules | L, split |
  | D | New shapes as data, each done when it passes A's contract | S each |
  | E | Race weights within a type's candidates, plus the race's finish, height and door width: the race says how a room is built, the type what it is | S-M |

  **Vertical links.** The user, 2026-12-10: "in some cases a connection might be directly above or
  below a shape. for example a room might connect to another via a pit or well". Ports come in
  three kinds, wall, floor and ceiling; a template marks where each may go (a dog-bone's lobe
  centres, a ring's court, an apse, a hall's end), the link's form picks the kind (a corridor a
  wall port; a pit, well or shaft a floor port above and a ceiling port below), and a room type
  may ask for one (a well room or sump at its centre) or offer none (a throne). Stage C lines up a
  vertical pair in plan by placing and turning both templates; A's contract holds a floor or ceiling
  port wholly on floor, clear of the walls and the narrowest part, walkable around, reachable from
  every door, its edge a drop or guarded, and its partner in line. Today's `slots` (a Bridge's cut
  in a ceiling, a pit or well's in a floor) are chosen on the Box before the shape, as doors are.

  C moves doors, so it is layout work and comes after step 393 and step 390's picks.
- **A look pass (Q8):** once several fields are in.

## Profile values (step 395)

Measured at master `34a9f93e` ([step 395](../S-395-race-baselines/requirements.md) task 1,
[S-395-Req-1](../S-395-race-baselines/requirements.md#s-395-req-1)) with step 394's scripts,
copied to `F:\Dev Projects\eq_s3d-scratch\s395\`: `race_homes.py` (now reads `zone@N`, a zone at
H = N u), `profile.py` (this table), `rows395.py` (the rows added to the Measures tables above),
plots in `plots\`. Thurgadin, Najena, Permafrost and Sol B are in the Measures tables; every run
went through [`scripts/heavy.py`](../../../../../scripts/heavy.py). Mirroring (field 4) is dropped
("Answers so far").

### How a measure becomes a value

| # | Field | Value |
|---|---|---|
| 1 | `height` | the stock rooms' median height in H, then the build's: raised to 3 H where stock is lower (394.Q1, "part way, about 3 H") |
| 2 | `size_mix` | the biggest room's area over the median room's, median over the zones |
| 3 | `shapes` | each class's share of rooms × 10, to the nearest 0.5; under 0.5 left out (T is step 394's T/U) |
| 5 | `finish` | the bell's peak, round(10 × (g − 0.11) / 0.81), g the median room's wall on the grid (in brackets): 0.11 is random walls, 0.92 the squarest stock zone |
| 6 | `door_width` | the median doorway, in H |
| 7 | `door_centred` | the share of doors within 0.2 of their wall's middle (random: 0.2) |
| 8 | `adjoin` | rooms into rooms: the share of links where two rooms touch with no passage |
| 9 | `ceiling` | domed when a quarter of rooms or more are domed, varied when the ceiling spread is 0.4 or more, else flat |
| 10 | `floor_relief` | the median room's p90 − p10 floor height, in H |

### Values

Marks: **(b)** borrowed from another race, **(m)** the midpoint of two races, **(j)** a judgement
over the measure, **(w)** weak ground. Every other value is the named zones' measure.

| Race (H u) | Source | 1 height, stock → build (H) | 2 size_mix | 3 shapes | 5 finish | 6 door_width (H) | 7 door_centred | 8 adjoin | 9 ceiling | 10 floor_relief (H) |
|---|---|---|---|---|---|---|---|---|---|---|
| human builder (6) | Befallen, Unrest | 2.3 → 3.0 | 6.9 | compact 5.5, long 2, ell 0.5, T 1, compound 1 | 9 (0.85) | 2.7 | 0.39 | 0.41 | flat | 0.03 |
| goblin (6) | Runnyeye, Droga | 2.7 → 3.0 | 8.3 | compact 4, long 2, ell 1.5, T 1.5, cross 0.5, compound 0.5 | 2 (0.30) | 4.7 | 0.30 | 0.48 | flat | 0.00 |
| gnoll (6) | Splitpaw, Blackburrow | 5.5 → 5.5 | 4.5 | compact 4, long 1.5, ell 0.5, T 2.5, compound 1.5 | 3 (0.39) | 4.1 | 0.30 | 0.64 | varied | 0.93 |
| kobold (5) | (b) the warrens: Runnyeye, Droga, Splitpaw, Blackburrow | 3.7 → 3.7 | 4.5 | compact 4, long 2, ell 1, T 2, compound 1 | 3 (0.32) | 4.3 | 0.30 | 0.64 | flat | 0.00 |
| orc (6) | (m) goblin (Runnyeye, Droga) and dwarf (Thurgadin at 6 u) | 3.0 → 3.0 | 10.5 | compact 4.5, long 2, ell 1, T 1.5, cross 0.5, compound 1 | 5 (0.53) | 4.5 | 0.33 | 0.48 | flat | 0.12 |
| troll (8) | (b) ogre's Oggok | 4.6 → 4.6 | 15.5 | compact 2.5, long 2, ell 1, T 2, cross 1, compound 1.5 | 3 (0.36) | 4.7 | 0.37 | 0.33 | domed | 0.24 |
| ogre (9) | Oggok | 4.6 → 4.6 | 15.5 | compact 2.5, long 2, ell 1, T 2, cross 1, compound 1.5 | 3 (0.36) | 4.7 | 0.37 | 0.33 | domed | 0.24 |
| froglok (5) | Upper and Lower Guk | 3.3 → 3.3 | 7.7 | compact 3.5, long 2, ell 0.5, T 2, cross 0.5, compound 1.5 | 7 (0.66) | 4.5 | 0.30 | 0.39 | varied | 0.36 |
| lizardman (6) | Cazic-Thule | 2.6 → 3.0 | 19.2 | compact 6, long 1.5, ell 2, compound 0.5 | 7 (0.71) | 3.3 | 0.38 | 0.25 | flat | 0.00 |
| sarnak (9) | Chardok | 4.4 → 4.4 | 5.0 | compact 5, long 0.5, ell 0.5, T 1, compound 3 | 5 (0.52) | 5.0 | 0.47 | 0.22 | varied | 0.42 |
| giant (22) | (w) Kael Drakkel, 8 rooms | 6.5 → 6.5 | 4.1 | compact 4, long 4, cross 1, compound 1 | 6 (0.59); 8 read at 12 u | 4.0 | 0.17 | 0.00 | domed | 0.06 |
| dwarf, own H (4) | Thurgadin A and B | 4.8 → 4.8 | 21.1 | compact 4, long 2, ell 1, T 2, cross 0.5 | 8 (0.76) | 4.1 | 0.38 | 0.58 | varied | 0.38 |
| dwarf, player H (6) | Thurgadin A and B | 3.3 → 3.3 | 12.7 | compact 4.5, long 1.5, ell 0.5, T 1.5, cross 0.5, compound 1.5 | 8 (0.76) | 4.3 | 0.37 | 0.48 | varied | 0.25 |
| dark elf, own H (5) | Najena | 3.0 → 3.0 | 6.8 | compact 4, long 1.5, ell 1, T 2, compound 1 | (j) 8; measured 4 (0.47) | 3.2 | 0.35 | 0.54 | flat | 0.01 |
| dark elf, player H (6) | Najena | 2.8 → 3.0 | 4.7 | compact 5.5, long 1.5, ell 1, T 1, compound 1 | (j) 8; measured 3 (0.38) | 3.0 | 0.27 | 0.36 | flat | 0.10 |

The ceiling's inputs (domed share, spread) are in the Measures tables and in `profile.md` beside
the scripts. Notes by row:

- **Kobold (b).** The four warren zones, as the user said (394.Q5, "kobold can use warrens as
  well"). Blackburrow's tall caverns lift the height to 3.7 H, above goblin's 2.7. Sol B's east
  half is a kobold-sized maze too, a possible kobold source; not used.
- **Orc (m).** Each value the midpoint of goblin and Thurgadin read at the orc's 6 u (394.Q3,
  "between goblins and dwarves"); the shapes are the shares' midpoint. Crushbone, the one orc
  zone, agrees on height (2.8 H), size mix (11.5) and centred doors (0.34), and differs on finish
  (4: 0.41 on the grid), rooms into rooms (0.69) and floor relief (1.2 H: a keep on a hill).
- **Troll (b).** Oggok's values in H, so a troll room is the ogre's at 8/9 the size (394.Q5,
  "troll can use the same baseline as ogre").
- **Giant (w).** Kael's 8 rooms at a giant's width. Read at 12 u Kael has 57 rooms, 73 % of their
  wall on the grid (finish 8), 23 % compound and 0.86 rooms into rooms: its halls open on its
  streets. Finish 6 is likely low; the other fields keep the 22 u reading.
- **Dwarf, both H.** In units the two readings agree: rooms 19 u tall read at 4 u, 20 u at 6 u.
  By H they differ as expected (4.8 H against 3.3 H; great hall 21 against 13). Against Kaladim,
  Thurgadin is lower (19 u against 27 u), a little squarer (0.76 against 0.69), with one far
  bigger hall (21 times the median against 6.6) and flatter floors (0.38 H against 0.85).
- **Dark elf, both H.** Najena is low and flat: 3.0 H (15 u), ceiling spread 0.11, floors level.
  Neriak's 7.1 H was its cavern roof, as the user expected (394.Q3). Najena's finish reads 4 on
  the grid, but its rooms are octagons: 87 % of the median room's wall is on the grid or its
  diagonals, and 31 % of its rooms have a quarter or more of their wall on the diagonals
  (Thurgadin 7 %, Neriak 12 %, the warrens 19 %). Dressed stone with chamfered corners: 8 (j).
  This overturns step 394's "no race cuts its corners at 45 degrees" for dark elves. At 6 u fewer,
  bigger rooms clear 7 H, and their wall reads rougher (0.38 on the grid).

### Where Permafrost's and Sol B's giants differ from Kael's

At a giant's width (21 u: their giants are `GIA`, race 18 in `racedata.txt`) neither zone is a
giant home: 86 % of Permafrost's floor and 92 % of Sol B's reads as passage, one room each. Both
are player-sized caves the giants share (ice goblins in Permafrost; kobolds and goblins in Sol B)
with a few big caverns, so all three zones were also read at 12 u and 6 u:

| At the same H | Kael | Permafrost (ice) | Sol B (fire) |
|---|---|---|---|
| wall on the grid (finish) | 0.73 (8) | 0.43-0.44 (4) | 0.48-0.55 (5) |
| height at 12 u | 8.9 (107 u, 4.9 giant H) | 4.7 (56 u, 2.7 giant H) | 6.8 (82 u, 3.9 giant H) |
| great hall / median at 6 u | 32 | 15 | 5 |
| rooms into rooms at 12 u; at 6 u | 0.86; 0.95 | 0; 0.62 | 0.14; 0.45 |
| shapes | long and compound | compound 20-28 % (lobed caves) | long and T |
| floor relief at 6 u (H) | 0.28 | 0.00 (ice floors) | 1.33 (sloping lava caves) |
| ceiling spread at 12 u | 0.60 | 0.25 (40 % domed, of 5 rooms) | 0.89 |
| doors centred | 0.29-0.30 | 0.35-0.38 | 0.31-0.35 |

Kael is the giants' own build: square, tall, a city of halls on streets. Permafrost and Sol B are
caves the giants live in: rough walls (finish 4-5), lower roofs (about 3-4 giant H), few rooms
opening into rooms, Sol B's floors sloping. Only the off-centre doors are shared. The giant row
stays Kael's (394.Q5); a cave giant would take a cave race's finish, a lower roof and Sol B's
relief.

