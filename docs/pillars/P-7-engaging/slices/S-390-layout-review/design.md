# Design — S-390 Layout review (roadmap step 390)

Written at master `7bf7fc84` (2026-12-09) for [S-390-Req-1](requirements.md#s-390-req-1). A design only:
nothing here changes code. It compares the shape of our room graphs with stock Classic to PoP
dungeons and ranks changes that would make ours more interesting. The user picks which become
steps ([task 3](tasks.md)).

The user, 2026-12-09: "while rooms are important, we want interesting layouts for them to exist
in. it all turtles down". The quality gate's bands ([P-7 DESIGN "Quality"](../../DESIGN.md#quality-generatorsqualitypy))
come from our own Draws, so until now nothing said how our graphs sit next to stock's.

## In short

- **Our graphs are about stock's shape, but much smaller.** At 16 to 30 rooms our loops, dead ends,
  hubs and depth fall inside the stock spread. But a default generate draws 5 rooms (the page) or
  3 to 14 (the rule planner), and the cap is 30. The stock dungeons measured hold 24 to 77 chambers
  (median 33), and that count misses their smallest rooms.
- **The graph layout's climax is not at the deep end.** At 30 rooms, a warren's climax is 1 or 2
  rooms from the entrance while its deepest room is 6 to 11 away; a fortress's is 1 to 8 of 7 to 14.
  Classic puts it at the deepest room in 12 of 18, never more than two links short.
- **The way in rarely changes height.** Along the route from the entrance to the climax, stock
  changes floor height by a storey or more 2 times (0 to 7); our graph layout 0.5 to 0.9 times
  on average, warren and cave never: their Levels sit off the main route. Classic has one Level.
- **Twelve themes, three graph shapes.** Fortress, mine delve and sunken ruin (and every theme on
  `classic_eq`) draw the very same graph for a seed; only warren and cave (`warren.toml`) and
  temple (its layer) differ.
- **Districts flatten the graph.** With Districts on, the sequential, factional and
  abandoned-versus-active relationships give the same graph (44 of 64 seed groups identical), and
  at 16 rooms most lose every loop (3 of 8 zones keep one, against 7 of 8 without Districts).
  Only intrusion adds links and drops.
- **Halls are long and alike.** Ours run 9.6 H door to door (cave 18 H) in every theme; stock zone
  medians run 1.3 to 11.7 H (median 5.9 H), and several stock zones are rooms opening straight
  into rooms.
- **Drops and returns are rare.** Stock: 11 % of passage ends drop
  ([step 31 decision 2](../S-31-district-races/archive.md#decisions)). Ours: drops only in intrusion
  Districts (about 1 per zone), and the graph layout drew no return in 64 intrusion zones.
- **The `branching` topology does nothing.** It gave the same graph as "as drawn" in all 144 graph
  draws and all 144 classic draws.

## How it was measured

### Ours

`F:\Dev Projects\eq_s3d-scratch\s390\our_graph.py` (scratch, not in the repo) draws each zone as a controls generate does (`ZonePlan.from_controls`, then
[`plan_to_spec`](../../../../../ai/expand.py)), spec only, no build. The room graph is every
corridor that joins two rooms; the entryway is no edge. 1,552 zones, no errors, under
[`scripts/heavy.py`](../../../../../scripts/heavy.py):

| Set | Grid | Zones |
|---|---|---|
| base | themes fortress, warren, temple, cave, mine_delve, sunken_ruin × layout classic, graph × topology as drawn, `linear`, `branching`, `looped` ([`ai/schema.py`](../../../../../ai/schema.py) `VALID_TOPOLOGIES`, [`layout.shape_topology`](../../../../../generators/layout.py)) × 5, 16, 30 rooms × seeds 1-8, moderate | 1,152 |
| verticality | the six themes, graph, 16 rooms, flat and dramatic, seeds 1-8 | 96 |
| Districts | fortress, classic and graph, 16 and 30 rooms, each relationship, plain and raced (a second District `warren` with goblins), seeds 1-8 | 256 |
| race | goblin and kobold warrens, giant fortress, graph, 16 rooms, as drawn and `looped`, seeds 1-8 | 48 |

The measures (`graphm.py` beside it, shared with the stock survey):

| Measure | Meaning |
|---|---|
| rooms | rooms in the graph (stock: chambers) |
| loops | cycle rank, edges − rooms + 1, and per room |
| dead ends | share of rooms with one link |
| hubs | rooms with 4 or more links |
| depth | links from the entrance to the farthest room (and over rooms); mean links to every room |
| on a loop | share of rooms on some loop |
| loop length | median rooms in a loop (minimum cycle basis) |
| route | the shortest way from the entrance to the climax (stock: to the farthest chamber); its share of the rooms, and the farthest any room sits off it |
| height change | share of links whose ends differ by a storey (20 u at a 6 u body, scaled by H); and on the route |
| Levels | our layout's whole-number Levels; how many, and changes on the route |
| hall | median corridor length door to door, in body heights H, and over the median room side |
| District crossings | links between Districts, and on the route |
| drops, returns, shafts, pits, bridges | corridors so marked in the spec (`CorridorSpec`) |

### Stock

`F:\Dev Projects\eq_s3d-scratch\s390\stock_graph.py` reuses step 6's
chamber split ([`scripts/dungeon_topology_survey.py`](../../../../../scripts/dungeon_topology_survey.py),
[step 6 design](../S-6-graph-layout/design.md), finding 5): the zone's walked WLD floor from the
RoF2 install (read only), rastered in 4 u cells per floor level; floor wider than 40 u is a
chamber, split at doorways; two chambers that touch or share a passage are linked. Hall length is
[`stock_room_shapes.hall_lengths`](../../../../../scripts/stock_room_shapes.py) (door to door through
the passage). The entry is the chamber nearest the zone-in label of the zone's map file
(`maps/*.txt`, see [RESEARCH "In-client EQ map files"](../../../../RESEARCH.md#in-client-eq-map-files-mapstxt));
the RoF2 install has maps only for Crushbone and Unrest, so the labels come from the classic set
in `F:\EQlegends\maps`, as step 6 did. Every graph was drawn over its map lines and read by eye
(plots in `F:\Dev Projects\eq_s3d-scratch\s390\plots\`).

What the method can't see: rooms under about 7 H across read as passage, so stock room counts are
low; a loop made only of passages is not counted, so stock loops are low too; floor under deep
water is not walked. Lower Guk is `gukbottom`, Upper Guk `guktop`, Sol A `soldunga`.

## Measures

### Stock, per zone

| zone | rooms | loops (per room) | dead ends | hubs | depth (per room) | mean depth | on a loop | loop length | route share | off route | height change | changes on route | span (H) | hall (H) | hall / side |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| befallen | 24 | 2 (0.08) | 0.29 | 3 | 9 (0.38) | 5.3 | 0.50 | 6.0 | 0.42 | 3 | 0.16 | 2 | 9 | 2.8 | 0.23 |
| najena | 25 | 4 (0.16) | 0.28 | 4 | 10 (0.40) | 6.1 | 0.44 | 3.0 | 0.44 | 3 | 0.07 | 0 | 5 | 10.6 | 1.00 |
| mistmoore | 27 | 5 (0.19) | 0.15 | 3 | 7 (0.26) | 3.6 | 0.63 | 5.0 | 0.30 | 4 | 0.26 | 2 | 16 | 4.9 | 0.29 |
| sebilis | 46 | 3 (0.07) | 0.39 | 4 | 13 (0.28) | 7.0 | 0.24 | 4.0 | 0.30 | 8 | 0.12 | 4 | 13 | 11.7 | 1.18 |
| paw | 33 | 1 (0.03) | 0.27 | 1 | 13 (0.39) | 7.4 | 0.09 | 3.0 | 0.42 | 7 | 0.06 | 2 | 10 | 1.3 | 0.13 |
| permafrost | 32 | 10 (0.31) | 0.09 | 6 | 8 (0.25) | 4.5 | 0.62 | 3.0 | 0.28 | 6 | 0.17 | 1 | 7 | 5.2 | 0.47 |
| chardok | 77 | 8 (0.10) | 0.17 | 5 | 25 (0.32) | 14.4 | 0.47 | 5.5 | 0.34 | 13 | 0.19 | 7 | 55 | 6.6 | 0.56 |
| blackburrow | 37 | 9 (0.24) | 0.16 | 4 | 8 (0.22) | 4.8 | 0.76 | 5.0 | 0.24 | 4 | 0.29 | 4 | 25 | 7.2 | 0.57 |
| *guktop* | 17 | 2 (0.12) | 0.24 | 0 | 11 (0.65) | 5.4 | 0.41 | 3.5 | 0.71 | 2 | 0.11 | 2 | 13 | 26.5 | 2.65 |
| *gukbottom* | 11 | 0 (0.00) | 0.36 | 0 | 5 (0.45) | 2.5 | 0.00 | — | 0.55 | 3 | 0.30 | 2 | 16 | 92.3 | 9.49 |
| *soldunga* | 14 | 1 (0.07) | 0.21 | 0 | 4 (0.29) | 2.6 | 0.21 | 3.0 | 0.36 | 4 | 0.21 | 2 | 6 | 11.4 | 1.14 |
| *runnyeye* | 18 | 5 (0.28) | 0.28 | 4 | 7 (0.39) | 3.9 | 0.61 | 4.0 | 0.44 | 2 | 0.32 | 3 | 14 | 13.5 | 1.27 |
| *kaesora* | 20 | 4 (0.20) | 0.30 | 3 | 9 (0.45) | 4.8 | 0.45 | 3.0 | 0.50 | 3 | 0.30 | 3 | 38 | 7.6 | 0.70 |
| *crushbone* | 29 | 10 (0.34) | 0.14 | 6 | 5 (0.17) | 2.7 | 0.79 | 3.5 | 0.21 | 4 | 0.16 | 0 | 6 | 1.3 | 0.09 |
| *unrest* | 13 | 7 (0.54) | 0.23 | 4 | 3 (0.23) | 2.0 | 0.77 | 3.0 | 0.31 | 2 | 0.21 | 2 | 8 | 2.8 | 0.12 |
| *kedge* | 1 | — | — | — | — | — | — | — | — | — | — | — | — | — | — |

**Kept: the first eight.** In italics, measured but left out of the bands: the Guks lose their
flooded halls (Upper Guk graphs only its west half; Lower Guk's rooms are under the width, so it is
eleven chambers strung on 92 H passages); Sol A's and Runnyeye's tunnels hold no chamber, so their
rooms and loops vanish; Kaesora's zone-in is a separate floor reached by a drop; Crushbone and
Unrest are mostly open ground cut into arbitrary chambers (Unrest's house, the dungeon part, is
under the width). These six are step 6's exclusions, for the same reasons. **Kedge** is under
water: no walked floor, one chamber. Mistmoore and Paw are new here: Mistmoore's castle interior
is partly under the width (its grounds and big halls read right); Paw's graph matches its map,
less some small rooms in its east block. No zone was counted by hand, and no web map was used. A
careful hand count from the maps of Kedge, the Guks and Sol A would fill those rows; it is not
done (open question 8).

**Stock bands (the eight kept; median, then min-max):** rooms 33 (24-77); loops per room 0.13
(0.03-0.31); dead ends 0.22 (0.09-0.39); hubs 4 (1-6); depth 9.5 links (7-25), 0.30 per room
(0.22-0.40); on a loop 0.48 (0.09-0.76); loop length 4.5 (3-6); route share 0.32 (0.24-0.44);
height change per link 0.17 (0.06-0.29), on the route 2 (0-7); span 12 H (5-55); hall 5.9 H
(1.3-11.7), 0.52 of a room side (0.13-1.18). Only two of the eight (Mistmoore, Blackburrow) have the
entrance on a loop, and in every kept zone every way from the entrance to the deepest chamber
passes one shared link (no second way in to the far end). Levels (from [step 7 design](../S-7-dungeon-verticality/design.md),
finding 7): 2 to 4, Najena 1.

### Ours (median over the zones in the row; changes on the route, drops, returns and bridges are means per zone)

| layout | set | rooms | loops / room | dead ends | hubs | depth (per room) | on a loop | route share | Levels | Level changes on route | height changes on route | hall (H) | hall / side | drops | returns | bridges |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| classic | as drawn | 5 | 0.00 | 0.60 | 0 | 3 (0.60) | 0.00 | 0.80 | 1 | 0 | 0 | 6.0 | 0.39 | 0 | 0 | 0 |
| classic | as drawn | 16 | 0.06 | 0.31 | 1 | 8 (0.50) | 0.31 | 0.56 | 1 | 0 | 0.02 | 6.8 | 0.50 | 0 | 0 | 0 |
| classic | as drawn | 30 | 0.10 | 0.23 | 1 | 11 (0.37) | 0.45 | 0.40 | 1 | 0 | 0.40 | 8.4 | 0.64 | 0 | 0 | 0 |
| classic | `linear` | 30 | 0.00 | 0.30 | 0 | 15 (0.50) | 0.00 | 0.53 | 1 | 0 | 0.13 | 8.0 | 0.64 | 0 | 0 | 0 |
| classic | `looped` | 30 | 0.13 | 0.20 | 1 | 10.5 (0.35) | 0.52 | 0.37 | 1 | 0 | 0.23 | 8.2 | 0.63 | 0 | 0 | 0 |
| graph | as drawn | 5 | 0.00 | 0.60 | 0 | 3 (0.60) | 0.00 | 0.80 | 1 | 0.42 | 0.50 | 8.4 | 0.70 | 0 | 0 | 0 |
| graph | as drawn | 16 | 0.12 | 0.31 | 2 | 6 (0.38) | 0.38 | 0.25 | 3 | 0.50 | 0.52 | 9.6 | 0.75 | 0 | 0 | 0.67 |
| graph | as drawn | 30 | 0.10 | 0.27 | 3 | 9 (0.30) | 0.38 | 0.20 | 3 | 0.83 | 0.85 | 9.6 | 0.81 | 0 | 0 | 1.17 |
| graph | `linear` | 30 | 0.00 | 0.40 | 2 | 9 (0.30) | 0.00 | 0.20 | 3 | 0.88 | 0.88 | 9.8 | 0.82 | 0 | 0 | 1.04 |
| graph | `looped` | 30 | 0.17 | 0.20 | 3 | 9 (0.30) | 0.53 | 0.17 | 3 | 0.58 | 0.58 | 9.7 | 0.80 | 0 | 0 | 1.12 |
| graph | flat | 16 | 0.12 | 0.25 | 2 | 5 (0.31) | 0.50 | 0.31 | 1 | 0 | 0 | 9.3 | 0.78 | 0 | 0 | 0 |
| graph | dramatic | 16 | 0.06 | 0.31 | 1 | 7 (0.44) | 0.25 | 0.31 | 3 | 1.02 | 1.15 | 10.0 | 0.73 | 0 | 0 | 0.60 |
| graph | Districts, sequential | 16 | 0.00 | 0.38 | 1 | 8 (0.50) | 0.00 | 0.28 | 2 | 0.50 | 0.50 | 8.0 | 0.63 | 0 | 0 | 0.88 |
| graph | Districts, sequential | 30 | 0.08 | 0.30 | 3.5 | 10 (0.33) | 0.30 | 0.20 | 3 | 1.38 | 1.38 | 9.2 | 0.77 | 0 | 0 | 1.25 |
| graph | Districts, intrusion | 16 | 0.22 | 0.16 | 2 | 7.5 (0.47) | 0.62 | 0.31 | 2 | 1.00 | 1.00 | 9.8 | 0.73 | 1.00 | 0 | 0.50 |
| graph | Districts, intrusion | 30 | 0.17 | 0.20 | 3.5 | 9.5 (0.32) | 0.57 | 0.22 | 3 | 1.38 | 1.38 | 9.1 | 0.77 | 0.88 | 0 | 0.88 |
| classic | Districts, intrusion | 30 | 0.15 | 0.18 | 1 | 11 (0.37) | 0.73 | 0.28 | 1 | 0 | 0.38 | 9.7 | 0.72 | 1.38 | 0.12 | 0 |
| graph | goblin warren | 16 | 0.25 | 0.19 | 2 | 4 (0.25) | 0.78 | 0.19 | 3 | 0.25 | 0.25 | 10.1 | 0.75 | 0 | 0 | 0.50 |
| graph | giant fortress | 16 | 0.09 | 0.31 | 1.5 | 6.5 (0.41) | 0.31 | 0.31 | 2.5 | 1.00 | 1.00 | 8.2 | 0.70 | 0 | 0 | 0.62 |

The `branching` rows equal the as-drawn rows draw for draw, so they are left out. Graph by theme at
30 rooms, as drawn: fortress, mine delve and sunken ruin are identical (loops 0.08 per room, depth
11.5, Level changes on the route 1.5, hall 9.1 H); temple 0.10, 8.5, 1.0, 9.6 H; warren 0.20, 7,
0, 9.8 H; cave 0.17, 7, 0, 18.1 H. The Districts' relationship rows other than intrusion equal the
sequential row (identical graphs in 44 of 64 seed groups; the rest differ by the raced District's
size). Giant zones keep 3.6 (as drawn) and 4.8 (`looped`) links over 250 u per zone
([P-7-104](../../OPEN.md#p-7-104)). Goblin and kobold warrens draw 5.5 pit ramps per zone; with
Districts, the raced goblin District 1.1 to 2.3.

**Climax depth** (graph against classic, 30 rooms, seeds 1-6, links from the entrance to the
climax / to the farthest room): warren graph 2/7, 2/7, 1/11, 2/8, 2/6, 2/6; fortress graph 5/8,
6/14, 1/9, 5/12, 8/11, 5/7; temple graph 7/10, 10/11, 7/8, 7/9, 6/7, 7/8. Classic: the climax is
the farthest room in 12 of 18, one or two links short in the rest.

## What stock does that ours doesn't

1. **Size.** Stock dungeons are 24 to 77 chambers before counting their small rooms; ours default
   to 5 and stop at 30. At 5 rooms there is no loop, no hub and 60 % dead ends in both layouts, so
   most of today's generates are a corridor with side rooms whatever the layout.
2. **A deep end.** Stock's farthest chamber is 7 to 25 links in (0.22-0.40 of the rooms) and the
   route there is a third of the zone (route share 0.24-0.44). Our graph layout's climax is often
   near the entrance, so the route to it is 0.17-0.25 of the zone, and a third of the rooms lie
   beyond it.
3. **Going down as you go in.** Stock's route changes floor height by a storey about twice (Sebilis
   4, Blackburrow 4, Chardok 7); the height is on the way. Ours puts its Levels on side branches
   (warren and cave: none on the route), and classic has one Level.
4. **A different shape per zone.** Stock's measures spread wide: loops 0.03 (Paw) to 0.31
   (Permafrost), dead ends 0.09 to 0.39, hall 1.3 to 11.7 H, span 5 to 55 H. Each zone has a
   character: Paw is one long chain, Permafrost a mesh, Sebilis a long trunk with many dead ends,
   Befallen tiers of short-linked rooms. Ours vary little by theme: three graph shapes for twelve
   themes, and every graph hall near 9.6 H.
5. **Rooms opening into rooms.** Paw (1.3 H), Crushbone (1.3 H), Befallen and Unrest (2.8 H) link
   their chambers mostly by short openings; our shortest theme median is 8.4 H (graph) or 6.0 H
   (classic).
6. **Falls.** 11 % of stock passage ends drop to a lower floor (p90 84 u); ours drop only between
   intrusion Districts, about one per zone.

## What ours does that stock doesn't

1. **Loops near the entrance.** About a quarter of our zones (graph 0.27, classic 0.19-0.23) put
   the entrance on a loop; stock does in 2 of 8. Goblin and kobold warrens do in 7 or 8 of 8, with
   two separate ways to the climax: shallower and more open than Blackburrow (depth 4 against 8).
2. **More Levels per zone, further apart.** Graph spans 18-21 H against stock's 12 H median, from
   3 Levels at 16 rooms (stock 2-4 Levels, but packed: Level gap 28 u, about 4.7 H, and our Level
   Height is far more, [step 7 design](../S-7-dungeon-verticality/design.md)).
3. **Built set pieces on the links:** water columns (0.1-0.25 per zone), Bridges over lower rooms
   (0.6-1.2), pit ramps for digging races, ladders, hidden walls (off by default). Stock has
   them too, but as one-offs per zone.
4. **Districts with Thresholds:** joined by one corridor (sequential, factional, abandoned) or
   breached by an intruder (6 crossings in intrusion zones). Stock zones of two parts (Permafrost's
   castle and cave, Guk's two halves) join by a few links ([step 31 decision 2](../S-31-district-races/archive.md#decisions):
   3).

## Proposals, ranked

Ranked by how much more interesting a layout gets for the work. Size: S at most 2 files, M at most
5, L split into steps. Risk: what may break, and what would hold it.

| # | Proposal | What it changes | Size | Risk |
|---|---|---|---|---|
| 1 | **The climax at the deep end.** The graph layout's `deep` node (the climax) lands at, or one link short of, the farthest room from the entrance, as classic does: either the rule sets grow the main path last into `deep`, or the climax is re-picked from the farthest rooms after growth. Add "climax depth over the deepest" to [`generators/quality.py`](../../../../../generators/quality.py) with a stock-informed band. | rules/topology recipes or the climax pick in [`generators/layout.py`](../../../../../generators/layout.py); pacing roles; quality | M | Low. Golden spec hashes and the recorded rooms move (a re-record); the rule set's dry-run shows it |
| 2 | **One grammar per theme, typed by the rules (step 372's graph layer).** Theme layers with their own motifs, read from stock: fortress, a gatehouse, a courtyard hub and wings; tomb, a long descending trunk with dead-end crypts (Sebilis, Paw); mine delve, long shafts with branching galleries; sunken ruin, a flooded loop; temple, ascending tiers to a sanctum; wizard lair, a maze of short-linked cells (Najena). [Step 372](../S-372-rule-features/design.md)'s "a rewrite rule's replacement names its type" goes in the same files, so each motif's rooms come typed (a `gatehouse`, a `crypt`); its feature recipe stays a room-level step after it. | new `rules/topology/layers/*.toml` and `themes.toml`; step 372's rule `type` key in [`generators/topology/rewrite.py`](../../../../../generators/topology/rewrite.py) | L (a step per few themes, after 372's graph layer) | Medium. Each layer's spread is held by a dry-run test per theme; quality bands per layout may need the per-theme key |
| 3 | **The way goes down.** Put the vertical rules (`descent`, `stair_hall`, `undercroft`) on the main path stage, so the route to the climax changes Level about twice, as stock does; give classic a Level per depth band. | weights in [`rules/topology/classic_eq.toml`](../../../../../rules/topology/classic_eq.toml) and [`warren.toml`](../../../../../rules/topology/warren.toml); classic's elevation | S (graph), M (classic) | Low for graph (rule weights only); classic's Levels touch elevation, stairs and the gate |
| 4 | **Districts keep their loops and differ by relationship.** Today Districts cut a 16-room zone's loops (3 of 8 keep one) and three relationships share one graph. Factional: two wings with a contested hub between them, loops in each; abandoned: a collapsed wing (more dead ends, one drop in); sequential: one long trunk through each. | [`generators/districts.py`](../../../../../generators/districts.py) and the District part of `layout.py` | M | Medium. District pacing, Threshold gates and gating's solvability; the District goldens move |
| 5 | **Stock-sized dungeons.** Default a dungeon to 20-30 rooms (rule planner sizes `medium` 5 to about 16, `large` 8 to about 24, `huge` 14 to 30 or more) and raise the cap toward 60. | [`ai/rule_planner.py`](../../../../../ai/rule_planner.py) `_SIZE_ROOMS`, the cap in [`ai/schema.py`](../../../../../ai/schema.py), the page's default | S to raise defaults; M to raise the cap | Medium: build time (the 5-minute budget), gate time, the map, quality bands keyed by room count. The cap needs a timing run first |
| 6 | **Drops outside Districts.** A `drop` edge tag in the rule sets (a fall to the room below, the way back elsewhere), at about stock's 1 in 10 passage ends, and a one-way intruder drawn as a whole so its return is laid ([P-7-71](../../OPEN.md#p-7-71), [P-7-138](../../OPEN.md#p-7-138)). Step 372's graph layer has the edge tags it needs. | rule sets; the drop pick in `layout.py`; gate | M | Medium: the gate's one-way check and strong connectivity hold it; a rule with a drop must keep a way back |
| 7 | **Halls that vary, rooms that adjoin.** A per-theme hall length (a wizard lair's cells 1-3 H apart, a mine's galleries 10-20 H), and an `adjoin` link for two rooms opening into each other with no hall. | rule sets (`hall` per theme), the Graph run, routing for `adjoin` | M | Medium: routing and the corridor gate; short halls carry less rise, so `adjoin` links must be on one Level |
| 8 | **Make `branching` do something, or drop it.** It equals "as drawn" today. Branching could ask for more hubs and dead ends (stock's Sebilis: 0.39 dead ends); or the word maps to "as drawn" and the control loses the value. | `layout.shape_topology`, the planner's topology words | S | Low |

**Where step 372 sits.** Its graph layer (rules name room types, edge tags for liquid crossings,
hidden walls and breaches) is the base of proposals 2 and 6, so it goes before them; its recipe
layer (features by room type) is a room step and comes after the layout proposals, as the user's
top-down order asks. Proposals 1, 3 and 8 need nothing from it and can go first.

### Related open items

| Item | What | Proposal |
|---|---|---|
| [P-7-71](../../OPEN.md#p-7-71) | Returns are rare: drops drawn per link; here the graph layout drew no return in 64 intrusion zones (classic 0.12-0.25 per zone) | 6 |
| [P-7-93](../../OPEN.md#p-7-93) | A Draw short of a pair's links stands (raced moderate 24, seed 2006) | 4 (District links) |
| [P-7-104](../../OPEN.md#p-7-104), [P-7-109](../../OPEN.md#p-7-109), [P-7-123](../../OPEN.md#p-7-123) | Tall and long links in raced zones; here giant fortresses keep 3.6 to 4.8 links over 250 u per zone | 3 and 7 (a descent on the route and shorter halls ask less of one link) |
| [P-7-131](../../OPEN.md#p-7-131) | A lava island carries no POI; the map draws no island or footbridge | not layout: step 372's recipe layer |
| [P-7-138](../../OPEN.md#p-7-138) | Every drop must read as a fall you can't climb, its way back elsewhere | 6 |
| [P-7-161](../../OPEN.md#p-7-161), [P-7-162](../../OPEN.md#p-7-162) | Bridges over liquid where liquid is the room's floor; types and features from rules | step 372; 2 |

## Open questions for the user

1. **Size.** Should a dungeon default to stock size (20-30 rooms) and the cap rise above 30
   (stock runs to 77)? Bigger zones cost build time.
2. **The climax.** Always the deepest room, or deep but sometimes at the end of a side branch (a
   boss off the main way)?
3. **Theme grammars.** Which themes get their own grammar first? The lead's guess: tomb, mine
   delve and fortress, since they share one graph today.
4. **Districts.** Should the relationship change the graph's shape (factional wings, an abandoned
   collapse), not just the labels?
5. **Drops.** Drops outside Districts, at about stock's 1 in 10 passage ends? And should an
   intruder be drawn one-way as a whole, so its return is always laid (P-7-71)?
6. **Halls.** May two rooms open straight into each other with no hall, as Paw's and Befallen's
   do?
7. **`branching`.** Make it ask for more branches, or fold it into "as drawn"?
8. **Stock rows.** Worth a hand count of Kedge, Sol A and the Guks from their maps, which the
   survey can't graph (under water, tunnels with no chamber, flooded halls)?

The order the lead suggests: 1, 3 and 8 now (small, no dependency); then step 372's graph layer;
then 2, 4 and 6 on top of it; 5 after a timing run; 7 last.
