# Design — S-455 A grammar per theme (roadmap step 455)

Written at master `22f41093` (2026-12-17) for [S-455-Req-1](requirements.md#s-455-req-1) to
[S-455-Req-4](requirements.md#s-455-req-4). The motifs and the stock measures are
[step 390's](../S-390-layout-review/design.md#stock-per-zone); the graph layer it builds on is
[step 372's](../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check),
as built by [step 454](../S-454-graph-tags/tasks.md).

## In short

- **Today the four `classic_eq` themes grow one graph.** Fortress, tomb, mine delve and sunken
  ruin load the same base set, and their wing layers add no rules (step 439), so the grown graph
  is the same for a seed. The layout's later passes split them a little (29 to 34 of 80 built
  graphs are still identical), but the shape measures are the same to the second decimal.
- **A base set per motif, not a layer** ([below](#a-base-set-per-motif-not-a-layer)). A layer can
  only add rules and weight; a tomb needs fewer loops than `classic_eq` grows, and a fortress a
  different start graph. So `tomb.toml`, `delve.toml` and `fortress.toml` join `classic_eq`,
  `warren` and `linear`, and the three themes' rows in `themes.toml` point at them.
- **Rooms are named by kind and node tag, not a `type` key.** [Step 372 decision 5](../S-372-rule-features/archive.md#decisions)
  settled it: the rule gives a kind and tags, `rules/rooms/purposes.toml` gives the type. The
  tomb and the mine delve need nothing new (their purposes already map their kinds); the fortress
  adds one tag, `courtyard`, and one purpose entry.
- **Each grammar is held by a dry-run band test**, fast enough for the quick tier, against the
  stock zones its motif is read from, plus "differs from `classic_eq`" checks in the motif's own
  direction. The built zones' climax, walk and quality are held by the existing gates.
- **Everything built for the three themes moves**, and so does every raced zone whose home is
  the fortress (giant, sarnak): goldens, room recordings, the step 454 tag rows for these themes.

## Today, measured

Spec-only draws as a controls generate makes them (step 390's method, `plan_to_spec`, graph
layout, `moderate`, no Districts, seeds 1-40), and the dry-run grow with the climax moved to the
far end (`grow` then `layout_engine.deep_to_far_end`, seeds 0-39). Scratch scripts in
`F:\Dev Projects\eq_s3d-scratch\s455\` (`measure.py`, `dry.py`). Means:

| at 30 rooms | loops / room | dead ends | hubs | depth (per room) | on a loop | route share | farthest off route | Level changes on route | entrance's first hub (links) |
|---|---|---|---|---|---|---|---|---|---|
| fortress, tomb, mine delve, sunken ruin (dry-run) | 0.13 | 0.23 | 3.8 | 8.7 (0.29) | 0.47 | 0.32 | 4.2 | 2.2 | 2.6 |
| fortress (built) | 0.12 | 0.24 | 3.2 | 9.1 (0.30) | 0.44 | 0.34 | 4.1 | 1.8 | 3.0 |
| tomb (built) | 0.12 | 0.25 | 3.7 | 9.1 (0.30) | 0.44 | 0.34 | 4.0 | 1.9 | 2.8 |
| mine delve (built) | 0.13 | 0.24 | 3.6 | 9.1 (0.30) | 0.45 | 0.34 | 4.2 | 1.9 | 3.3 |
| temple (built, for reference) | 0.10 | 0.30 | 4.0 | 9.0 (0.30) | 0.36 | 0.33 | 4.1 | 2.2 | 2.8 |
| warren (built, for reference) | 0.25 | 0.13 | 4.2 | 6.4 (0.21) | 0.77 | 0.25 | 4.3 | 2.1 | 1.0 |

At 16 rooms the `classic_eq` themes read 0.11 loops per room, 0.28 dead ends, depth 6.7 (0.42),
route share 0.48, 1.4 to 1.5 Level changes on the route. The climax is the deepest room in 237 of
the 240 built `classic_eq`-theme zones; mine delve 16 rooms seeds 6 and 18 sit two links short,
30 rooms seed 22 one link short (Job B's passes after pacing, as step 432 found).

## The three motifs in graph terms

Stock numbers are step 390's ([stock, per zone](../S-390-layout-review/design.md#stock-per-zone)).
Each band is for the dry-run mean over seeds 0-39 at 30 rooms; at 16 rooms the test asks only the
motif's direction against `classic_eq` and the quality gate's bands, because small graphs sit
high on dead ends and depth whatever the rules (`classic_eq.toml`'s header).

### Tomb: a long descending trunk with dead-end crypts

Read from Sebilis (loops 0.07 per room, dead ends 0.39, depth 0.28 per room, route share 0.30,
4 height changes on the route) and Paw (0.03, 0.27, 0.39, 0.42, 2). One way down, rooms hung
off it, almost no second way round.

| measure | band at 30 rooms | today |
|---|---|---|
| loops per room | 0.03-0.08 (1 or 2 loops: the quality gate asks at least 1 from 23 rooms) | 0.13 |
| dead ends | 0.27-0.39 | 0.23 |
| depth per room | 0.28-0.39 | 0.29 |
| route share | 0.30-0.42 | 0.32 |
| Level changes on the route | 2-4 | 2.2 |
| motif: farthest room off the route | at most 3 (crypts are short) | 4.2 |

How: the start graph is `classic_eq`'s (entrance, a placeholder, the deep end, a vault). A
"Trunk" stage with about a third of the budget grows the way in line: `descent` (a chamber, a
stair down) carries most of the weight, with `lengthen`, a narrow `passage` and a long hall in
line with a crypt off each side (the temple's nave shape, as `lair` dead ends). A "Crypts" stage
hangs one- and two-room dead ends off trunk rooms (a `lair`; a hall with a `lair` behind it). No
"Loops" stage; one `ring` at a low weight keeps the gate's one loop. The finishing stage grows
by `annex` and `finish`, not `deepen`, so crypts stay short and the trunk's end stays the deepest
room: the climax swap (`deep_to_far_end`) then has nothing to move, and the vault is the trunk's
end, not a crypt. Purposes already map the kinds (`passage` a passage, `hall` a ritual chamber,
`lair` an ossuary, the deep end the vault).

### Mine delve: shafts going down with branching galleries

No mine is among stock's eight kept zones (the Guks and Sol A, the nearest, are left out), so the
bands come from the motif within stock's spread: the route's height changes near the top of
stock's 0-7 (Chardok 7, Sebilis and Blackburrow 4), few loops (galleries are dug, not ringed),
and long side branches at their own Level.

| measure | band at 30 rooms | today |
|---|---|---|
| loops per room | 0.03-0.10 | 0.13 |
| dead ends | 0.25-0.39 | 0.23 |
| depth per room | 0.28-0.40 | 0.29 |
| route share | 0.28-0.42 | 0.32 |
| motif: Level changes on the route | 3-5, and more than the tomb's | 2.2 |
| motif: farthest room off the route | 3-5, and more than the tomb's | 4.2 |

How: a "Shafts" stage (about 0.3 of the budget) grows the way down: a small `passage` landing
and a stair down (`below`) most of the time, `lengthen` the rest. A "Galleries" stage hangs
two- and three-room runs off the landings on one Level (`rel = "level"`: a `hall` with
`chamber`s behind it), a side shaft (a stair down off the way to a placeholder that grows its own
gallery) and a flooded sump (`lair`, `below`, with the base set's `swim` chance). A low-weight
cross-cut (a ring of four joining two galleries) keeps the one loop. Purposes map `passage` to a
passage, `hall` to a collapsed gallery or forge, `lair` to a sump.

### Fortress: a gatehouse, a courtyard hub, wings round it

Read from Chardok (loops 0.10, dead ends 0.17, 5 hubs, route share 0.34), Permafrost's castle
(0.31, 0.09, 6, 0.28) and Mistmoore (0.19, 0.15, 3, 0.30): more loops, fewer dead ends, more
hubs than a tomb, and you come in through one gate into an open middle.

| measure | band at 30 rooms | today |
|---|---|---|
| loops per room | 0.13-0.25 | 0.13 |
| dead ends | 0.09-0.20 (the wings still need branches of 2-4 rooms with one way in to claim) | 0.23 |
| hubs | 4-6 | 3.8 |
| depth per room | 0.22-0.32 | 0.29 |
| route share | 0.25-0.34 | 0.32 |
| motif: the entrance's one neighbour is a hub (the courtyard) | every graph from 8 rooms | 2.6 links to the first hub |
| entrance on a loop | never (stock: 6 of 8 zones) | never |

How: the start graph is the entrance (the gatehouse: `purposes.fortress` already types it so),
one link to a huge `hub` tagged `courtyard`, and from the courtyard the way on to the deep end
(the throne) and two placeholder wings: four links, the driver's cap. A "Wings" stage grows the
wings with rings (`loop`, `ring`) and `crossroads`; a "Keep" stage puts the way to the throne
through a hub. Dead ends come from `branch` and `side_wing` at low weight, enough for the
garrison, cells and treasury to claim. One new tag, `courtyard` (`rules/tags/tags.toml`), and one
`[[purpose]]` entry (`kind = "hub"`, `tag = "courtyard"`, theme fortress) type the courtyard a
`battle_arena`, the open yard among today's types; a `courtyard` type of its own is a room-layer
item, not this step.

## A base set per motif, not a layer

[Step 390](../S-390-layout-review/design.md#proposals-ranked) proposed theme layers. Measured
against the loader (`ruleset.merge`), a layer can't carry these motifs:

- **A layer only adds.** It adds rules, adds weight to a base stage (`[stages."X"] apply` sums
  with the base's), and inserts stages. It can't lower `classic_eq`'s loop weights or drop its
  "Loops" stage, so a tomb layer can't get under 0.13 loops per room. The authoring guide also
  promises a layer never edits its base; a layer that could zero base weights would break that
  for every layer.
- **A layer can't change the start graph or the shares.** The fortress's gatehouse and courtyard
  are its start; the tomb's trunk is a third of the budget against `classic_eq`'s 0.12.

So each motif is a base set: `rules/topology/tomb.toml`, `delve.toml`, `fortress.toml`, each
named for its motif so another theme can take it later (a corrupted sanctum the tomb, a lava forge
the delve, a war city or an ice keep the fortress; not in this step). The cost is copying the
rules every dungeon set carries: the big-race rules (`great_hall`, `deep_hub`, `deep_hub_large`,
`cave_hub`, step 411), the finishing rules, the `way_in` weights and the `swim`/`hidden` chances
(step 454). The band test checks every dungeon base set carries the raced rules and the shared
chances, so they can't drift apart. The wing layers these themes take add the new set to their
`fits` (treasury, workings, drowned, garrison, cell_block).

**The topology words.** `ai/rule_planner.py` `_TOPOLOGY_SETS` sends "branching" words
("dead ends", "few loops", "branches") to `classic_eq`, which would drop a tomb's grammar for "a
tomb with dead ends". Since [step 432](../S-432-deep-climax/tasks.md) branching is a fork pass in
the engine, so "branching" names no set: the theme's own set grows, and the fork makes it branch.
"linear" and "looped" still name `linear` and `warren`: they ask for a different shape. This
moves the build of a branching prompt on the `warren` and `cave` themes (from `classic_eq` to
their own set); task 1 counts what moves.

## The bands, and how they are held

`tests/test_theme_grammars.py` (task 1), like [`tests/test_ruleset_warren.py`](../../../../../tests/test_ruleset_warren.py):

- **Dry-run, quick tier.** Per theme, `load_for_theme(theme)`, `grow` over seeds 0-39 at 16 and
  30 rooms, then `deep_to_far_end`. At 30 rooms each measure's mean is inside its band above; at
  16 and 30 the motif's direction holds against `classic_eq` over the same seeds (tomb: fewer
  loops, more dead ends, shorter side branches; delve: more Level changes on the route than the
  tomb; fortress: more loops and fewer dead ends, the courtyard next to the entrance). Every graph
  passes `invariant_violation` and `tag_violation`. A theme's bands are skipped until its task.
- **The built zone, gate tier.** The climax is the deepest room or one link short in at least 97 %
  of each theme's built zones (seeds 1-40, 16 and 30 rooms, read through `shared_results`), as
  quality's `climax_depth` band already asks, and two links short never more often than today's
  3 of 80.
- **The step 454 rows.** The three themes' swim, hidden and `way_in` bands in
  `tests/test_graph_tags.py` are re-measured with `scripts/rule_feature_survey.py` on the new
  grammar. Water columns are per planned stair, so that rate should hold at the same chances;
  hidden walls are per zone and follow the loops (a tomb's fewer loops leave fewer shortcuts), so
  that band moves with the graph, the before and after in the commit.
- `scripts/topology_rules.py dry-run` prints the band measures (route share, Level changes on the
  route, farthest off the route, hubs, the entrance's first hub) beside today's three, so an author
  tunes a grammar against the same numbers the test reads.

## What moves

- Every build of a tomb, mine delve or fortress on the graph layout, and of a raced zone whose
  home theme is the fortress (giant, sarnak), outdoor dungeons of those themes included. The
  classic layout, cities, and every other theme are unchanged, which the goldens of the other
  themes prove.
- Goldens that hash those specs (`tests/test_topology_levels.py` and the graph-layout goldens);
  `scripts/record_rooms.py` recordings `fortress_goblin_built`, `tomb_froglok`,
  `outdoor_tomb_goblin`, `mine_delve_ogre_rough` and the cut fixture `mine_delve_rock` (the
  `fortress` classic-layout recording stays); `record_worlds --check` where a World holds one.
  Each task re-records its theme's and names what moved in its commit.
- The look queue: open looks pinned to a seed of these themes build another zone. Each task
  re-points them as [`docs/LESSONS.md`](../../../../LESSONS.md) says ("A layout change moves
  every open look's rooms") and names them for the lead.
- Not moved: Districts. A districted zone still grows its theme's set and is cut after the grow;
  a District's own shape is proposal 4's step.
