# Writing topology rules

This guide is for anyone writing a rule set for the graph layout engine
(roadmap step 6), whether you edit the TOML by hand or have a model write
it. It explains what the rules do, goes through the file format field by
field, uses the shipped files as worked examples, shows the check, dry-run
and draw loop, and lists the traps that are easy to fall into.

The design is in `docs/pillars/P-7-engaging/slices/S-6-graph-layout/design.md`. The
code is in `generators/topology/`: `ruleset.py` loads and checks files,
`rewrite.py` grows graphs, `wings.py` hands side branches to wings, and
`draw.py` draws them.

Graph is the default layout for `dungeon` and `outdoor_dungeon` zones
(graph-layout task 21), so a request that names no layout grows its rooms by
these rules. For Classic (TinyKeep), pick Classic under Layout in the
Controls panel, or pass `--layout classic` on the command line.

## What graph rewriting is here

The engine follows shaggydev's "Graph rewriting" (2022-11-20). A dungeon
starts as a small abstract graph with no coordinates. Some of its nodes are
placeholders (kind `Area`). A **rule** is a pattern and a replacement: find
the pattern in the graph (the *match*), take it out, put the replacement in,
and say where the removed nodes' connections to the rest of the graph go.
Rules run stage by stage until no placeholder is left and the graph has
exactly the requested number of rooms. A placement function then lays the
rooms out (a spring layout), and the corridor router joins them.

The terms used below:

- A **node** is a room or an `Area`. A room has a kind (`chamber`, `lair`,
  and so on) and a size class (`tiny` to `huge`).
- An **edge** is a connection, which later becomes a corridor. It can say
  which way the floor goes (`above`, `below`, `level`) and can carry tags
  such as `threshold`.
- A **rule set** is one TOML file: a start graph, rules, and a **recipe**
  (ordered stages, each with rule weights and a share of the room budget).
- A **theme layer** adds rules and stages to a base set for one theme, or
  claims a wing (see "Wing layers"). `themes.toml` says which theme uses
  which base set and layers.

## Files

```
rules/topology/
  classic_eq.toml          base set: the classic EQ dungeon
  warren.toml              base set: kobold / gnoll burrows (task 6)
  linear.toml              base set: one way through, few side rooms (step 75)
  tomb.toml                base set: a long way down with dead-end crypts (step 455)
  delve.toml               base set: shafts going down, galleries off the landings (step 455, the mine_delve theme)
  fortress.toml            base set: a gatehouse, a courtyard hub, wings round it (step 455)
  tag_showcase.toml        test set: one wing for each of five room tags, to look at in the viewer
  layers/temple.toml       theme layer: a nave with side chapels
  layers/<wing>.toml       wing layers: one tagged wing each (see "Wing layers" below)
  themes.toml              theme -> base set + layers
  README.md                points here
rules/walls/
  built.toml, hewn.toml, rough.toml   wall styles (see "Wall styles")
```

A base set's `[set] name` must match its file name without `.toml`, and so
must a layer's `[layer] name`, because the theme map finds files by name.

## The format, field by field

The files are TOML, read with Python's `tomllib`. Every node and edge is a
small inline table (`{id = "x", kind = "Area"}`). An inline table has to fit
on one line, but an array can span lines.

### `[set]`

| field | required | what |
|---|---|---|
| `name` | yes | the file name without `.toml` |
| `description` | yes | one line, shown on the drawn page |
| `placement` | yes | a placement name; only `"spring"` exists today |
| `kinds` | no | extra room kinds beyond the base vocabulary, lower case, for example `["burrow"]` |
| `coherence` | no | how strongly rooms lean toward their neighbours, per Scale, 0 to 10: `coherence = { finish = 7 }` (see "Scales") |
| `start_nodes` | yes | the start graph's nodes (see Nodes); exactly one `entrance` |
| `start_edges` | no | the start graph's edges (see Edges) |

The base kinds are `Area` (the placeholder) and the room kinds `entrance`,
`chamber`, `passage`, `hub`, `lair`, `hall` and `deep`.

### Nodes

| field | where | what |
|---|---|---|
| `id` | everywhere | unique within the rule (or the start graph) |
| `kind` | everywhere | a kind of the set: `Area`, a room kind, or one from `kinds` |
| `size` | `start_nodes`, `replace` | required on every room node and not allowed on an `Area`: `tiny`, `small`, `medium`, `large`, `huge` |
| `shape` | `start_nodes`, `replace` | optional: `"auto"` (the default: the wall style picks by kind), `"rect"` (the plain Box), or the name of any shape template in `rules/shapes/` (today `"blob"`, `"long"`, `"cut"`, `"ell"`, `"cross"`, `"bone"`, `"tee"`, `"clover"`; see "Shape templates") |
| `district` | `start_nodes`, `replace` | optional whole number, default 0: a District label. The build doesn't turn these labels into Districts yet |
| `wing` | `start_nodes`, `replace` | optional: a table of `[wings]` in `rules/rooms/scales.toml`. What grows from the node inherits it (see "Scales") |
| `tags` | everywhere | optional: tags declared in `rules/tags/tags.toml`. What grows from the node inherits them; on a match node, the node matches only nodes that carry them all (see "Scales") |
| `look` | `start_nodes`, `replace`, on a room only | optional: a look of `rules/materials/materials.toml`, the room's own floor and wall. What grows from it doesn't inherit it (see "Scales") |
| `way_in` | `start_nodes`, `replace`, on the `entrance` only | optional (step 454): the entryway's shapes by weight, `way_in = { z = 8, l = 11, straight = 9, u = 1, winding = 5 }` (stock's 34 passages, and every dungeon base set's). Each weight is 0 or more, and at least one is above 0. The build draws one shape at the weights and, where it doesn't fit, tries the others that have a weight. An entrance with no `way_in` gets no entryway |

Match nodes take `id`, `kind` and, optionally, `tags`. A room kind in a match
may also take `size`: the node then matches only rooms of that class
(`{id = "c", kind = "chamber", size = "huge"}`, step 411). An `Area` in a
match takes no size.

### Edges

| field | what |
|---|---|
| `a`, `b` | node ids within the same list: match ids for `match_edges`, replacement ids for `edges`, start ids for `start_edges` |
| `rel` | optional: `above`, `below`, `level` or `any` (the default). It reads "b relative to a": `{a = "p", b = "x", rel = "below"}` means x is below p |
| `tags` | optional. `["threshold"]`; `["bridge"]` (step 7: the edge, on one Level, is a Bridge over the lower room that one of its rooms is stair-joined to, and the placement lines it up across that room); or a graph-layer tag (step 454). The graph-layer tags are `swim` (only with `rel` `above` or `below`: its stair is built as a water column), `hidden` (a hidden wall in its corridor), `breach` (only between nodes whose `district` labels differ, never with `threshold`; the build makes none from a rule until the graph grows its own Districts) and `drop` (step 457: the link may be built as a one-way fall, with the build picking the high end where the floors are known; never with `threshold`, `swim` or `bridge`) |
| `chance` | optional, on a rule's `edges` only (step 454): tags the edge takes only some of the times its rule applies, `chance = { swim = 0.12 }`. It takes `swim`, `hidden` and `drop`, each above 0 and at most 1, checked as if the tag were always there (so a `drop` and a `swim` never go on one edge), and never also in `tags`. The chances are drawn off the grow's own stream, so the graph grows the same with or without them, and a placement the tag would make unsafe applies untagged. A `hidden` won by chance is settled on the finished graph. The Hidden walls control scales the `hidden` chances: `none` 0, `few` as written, `many` times 4.5 |

**Graph-layer tags are safe** (step 454). Growing refuses an application that
leaves the `deep` room reachable only through `swim` or `hidden` edges, or
any room reachable only through `hidden` ones, except a secret dead end (a
room whose only edge is hidden). The build adds its own checks (a column
needs a stairwell, a panel a clear doorway). A tagged edge it can't build is
built plain, and the sidecar's layout block says why (`swim.plain`,
`hidden.plain`). An untagged edge never becomes one. The entryway's shape is
the entrance node's `way_in` (see Nodes), not an edge tag. A city, or a
dungeon on the classic layout, grows no rule graph, so it keeps its own draws
of water columns, hidden walls and the entryway's shape.

There is at most one edge per pair of nodes, and no edge joins a node to
itself. Since step 7, an `above` or `below` edge joins rooms on different
Levels by a stair, and the Verticality control scales the rules that make
them (see [`rules/topology/README.md`](../rules/topology/README.md)).

### `[rules.<name>]`

| field | required | what |
|---|---|---|
| `description` | yes | one line, shown on the drawn page |
| `match` | yes | 1 to 3 nodes, matched by **exact kind** |
| `match_edges` | no | edges that must join the matched nodes. The match is *induced*: no other edge may join them |
| `match_hops` | no | `{ p_q = [lo, hi] }`: match nodes p and q are lo to hi hops apart, with lo at least 2 and at most hi, so they are never adjacent. The key is the two ids joined by `_` |
| `replace` | yes | the nodes that take the match's place |
| `edges` | no | edges among the replacement nodes |
| `reattach` | yes | for **every** match id, a non-empty list of replacement ids that take its outside edges |
| `when` | no | conditions on the build (see below); the rule is offered only when all of them hold |
| `once` | no | `true`: the rule applies at most once per graph, then the driver stops offering it (step 411) |
| `first` | no | `true`: each step of a stage draws among its `first` rules not yet applied before the rest; the others are drawn only when none of them can apply (step 415) |

**Kept and new nodes.** A replacement node that reuses a match id is the same
graph node. It keeps its id and its edges to the outside nodes (through
`reattach`). If its kind is unchanged, it also keeps its size, shape,
district, wing and `way_in`. If the kind changes, it takes the replacement's
size, shape, district and `way_in`, and keeps its wing unless the replacement
names one. Either way it keeps its own tags and look, and adds any the rule
gives it. Every other replacement id is a new node and gets a fresh id
(`n000`, `n001`, and so on). A new node takes the tags of every matched node.

**Reattach.** A matched node's *outside edges* are its edges to nodes outside
the match. `reattach = { x = ["x"] }` moves all of them to one target.
`reattach = { x = ["x", "y"] }` splits them. They are sorted by the outside
neighbour's id and cut into contiguous chunks, one per target in the listed
order, with earlier targets taking the larger chunks: edge i of E goes to
target `i * k // E` of k. A moved edge keeps its relation and tags. This is
the article's "specify where external connections end up", and it keeps the
graph connected with no extra work.

**`when`.** The keys are `theme`, `race`, `race_scale`, `zone_type` and
`room_count`. Each value can be an exact value, a list (any of), or, for
numbers, a comparison string such as `">=1.5"` (operators `>=`, `<=`, `==`,
`!=`, `>`, `<`). Text keys take the values from the schema: themes such as
`temple` or `warren`, races such as `ogre` or `kobold`, and zone types
`dungeon`, `city`, `wilderness` or `outdoor_dungeon`. A key the build doesn't
set fails its condition.

### `[[recipe]]`

| field | what |
|---|---|
| `stage` | a name, unique in the recipe |
| `apply` | `{ rule = weight, ... }`, with weights above 0 |
| `share` | a number above 0 and at most 1, the stage's part of the room budget, or `"rest"` on the last stage |

The recipe has three rules:

- Numeric shares add up to at most 1.
- The last stage, and only the last, is `"rest"`.
- The rest stage must include a rule that turns an `Area` into a room (its
  match has an `Area` and its replacement has none).

How a stage runs: its budget is `round(share x n)` (rounded half up) plus
whatever earlier stages left unspent. The budget is counted in **rooms plus
Areas**, since an Area is a room to come, so `lengthen` spends 1 and `finish`
spends 0. Each step picks a rule by weight among the stage's rules that have
a legal placement, then picks one of that rule's placements at random. A
stage that runs out of legal matches ends early and passes its leftover
budget on. The rest stage runs until the graph has exactly n rooms and no
Area. If it gets stuck, the grow raises `TopologyError`.

### Layers (`layers/<name>.toml`)

| table / field | what |
|---|---|
| `[layer] name`, `description` | as for a set |
| `[layer] fits` | the base sets this layer can be merged onto |
| `[layer] kinds` | extra kinds the layer uses (declare a base set's extra kind here too if you use it) |
| `[rules.<name>]` | as in a set; a name must not clash with the base's rule names |
| `[stages."<base stage>"] apply` | weights added to a base stage (on top of its existing weights) |
| `[[insert]] after, stage, apply, share` | a whole new stage after a named base stage; several inserts after one stage keep their file order |
| `[wing] tag, rooms, near, chance, finish` | a wing layer's claim (see "Wing layers" below); a wing layer adds no rules or stages of its own |

A layer never edits its base. The loader merges them and checks the merged
recipe again (shares still at most 1, the rest stage still last).

### `themes.toml`

```toml
default = { base = "classic_eq" }
temple  = { base = "classic_eq", layers = ["temple"] }
```

The keys are `default` (required) and dungeon theme names. A theme the file
doesn't list uses `default`. A request can name a base set instead of the
theme's, and the theme's layers still apply when their `fits` includes it.
An entry may also set `hall` (step 459, 0.25 to 4, default 1: it multiplies
the plan's Hall length) and `adjoin` (0 to 1, default 0: the share of plain
same-Level links whose rooms open straight into each other). A `[races]`
table at the end of the file names each race's home theme.

### Wing layers

Sixteen layers each give a theme one tagged wing. `rules/rooms/purposes.toml`,
`scales.toml` and `rules/decor/rooms.toml` then turn the tag into what the
wing's rooms are for, how they're kept and what they hold:

| layer | tag | fits | what the wing becomes | themes |
|---|---|---|---|---|
| `crypt` | crypt | classic_eq | ossuaries and rite rooms | temple, corrupted_sanctum, sunken_ruin |
| `garrison` | garrison | classic_eq, fortress | barracks, armouries, guard posts | fortress, war_city, ice_keep |
| `cell_block` | prison | classic_eq, fortress | cells and guard rooms | fortress, war_city, wizard_lair, ice_keep |
| `treasury` | treasury | classic_eq, tomb, fortress | guard rooms, stores, vaults | fortress, tomb, wizard_lair |
| `workings` | mine (with the old_mine finish) | classic_eq, delve | galleries, stores, a smithy | mine_delve, lava_forge |
| `drowned` | flooded | classic_eq, delve | flooded galleries and sumps | mine_delve, sunken_ruin |
| `arcane` | arcane | classic_eq | laboratories, summoning halls | wizard_lair |
| `profane` | profane | classic_eq | altars, cells, summoning halls | corrupted_sanctum |
| `forgeworks` | workshop | classic_eq | forges, stores, armouries | lava_forge |
| `sacred` | sacred | classic_eq | shrines and ritual chambers | temple |
| `frozen` | frozen | classic_eq, fortress | rooms the cold has taken (frozen implies ice) | ice_keep |
| `ruined` | ruined | classic_eq, delve, tomb | collapsed galleries | tomb, sunken_ruin |
| `den` | den | warren | nests and caverns | warren, cave |
| `infested` | infested | warren | nests: warrens and grottoes | warren |
| `pools` | flooded | warren | pools and sumps | cave |
| `fungus` | fungus | warren, delve | grottoes and sumps | mine_delve, cave |

A wing layer adds no rooms (step 439). A zone has exactly the rooms its
request asks for, so a wing laid out on top of the base set used to take its
rooms from the base rules' side rooms, loops and great halls. Instead, the
base set grows the zone as it would with no wings, and then each wing
**claims** one side branch the rules grew and tags its rooms. The layer
carries a `[wing]` table in place of rules and stage weights:

```toml
[wing]
tag    = "crypt"     # a tag of rules/tags/tags.toml, put on every claimed room
rooms  = 4           # the branch size it takes first, 2 to 4 (default 3)
near   = "deep"      # "deep" (default) or "entrance": which end of the zone it leans to
chance = 1.0         # 1 (default): every zone with a free branch; under 1, that chance
finish = "old_mine"  # optional: a wing finish of rules/rooms/scales.toml for its rooms
```

| layer | rooms | near | chance |
|---|---|---|---|
| `crypt`, `garrison`, `cell_block`, `arcane`, `profane` | 4 | deep (garrison: entrance) | 1 (cell_block 0.2) |
| `treasury`, `workings`, `drowned`, `forgeworks`, `sacred`, `frozen`, `den`, `infested`, `fungus` | 3 | deep | 1 (treasury and den 0.1, infested 0.5) |
| `pools`, `ruined` | 2 | deep (ruined: entrance) | 1 (pools 0.1) |

How the claim works (`generators/topology/wings.py`):

- **A branch** is a group of 2 to 4 joined rooms whose every link to the rest
  of the zone goes to one room, its gate. Neither the entrance nor the deep
  room is in it or is its gate, so it hangs off the way and is never the
  climax's own branch.
- **When:** the layout engine claims after growing (and, for `branching`,
  after its forks) and after it moves the climax to the far end
  (`layout_engine.deep_to_far_end`), so no wing takes the climax's branch.
- **Which:** among the free branches (no room of another wing, and no room
  that already has a tag or wing finish), a wing takes one of its own size
  first, then the deepest from the entrance (the nearest, for
  `near = "entrance"`), with the build's rng breaking ties. Wings claim in the
  theme's layer order, and two never share a branch.
- **None free:** a wing with a chance under 1 goes without. A wing with
  chance 1 takes a smaller claim instead (step 440): a lone dead end with its
  gate room, or the side rooms hung off one gate next to the entrance when
  they come to 2 to 4 rooms, but never the entrance, the deep room or a room
  behind it. With nothing to claim even then, the zone goes without that
  wing. A small zone has few side branches, so it loses wings most often.

Because the tag goes on the finished graph, no base rule grows from a tagged
placeholder. (A wing left as one tagged placeholder spread its tag to
everything that grew from it, and took up to two thirds of a zone.) A theme
keeps the base set's dead-end and loop bands as grown, since the claim
changes no link. The `dry-run` lists how often each wing claimed a branch,
and the rule editor's graph preview and `draw`'s example graph show the
claim.

## Worked example: `classic_eq`

[`rules/topology/classic_eq.toml`](../rules/topology/classic_eq.toml) is
the classic EQ dungeon. The excerpts below leave out the entrance's `way_in`
and the edges' `chance` tables. Its start graph is the entrance, one
placeholder and the deep end:

```toml
start_nodes = [ {id = "e", kind = "entrance", size = "medium"},
                {id = "a", kind = "Area"},
                {id = "d", kind = "deep",     size = "huge"} ]
start_edges = [ {a = "e", b = "a"},
                {a = "a", b = "d"} ]
```

`lengthen` makes the way through longer. The placeholder's two outside edges
(the way in and the way on) split one each, so `y` sits further along:

```toml
[rules.lengthen]
description = "The way through gets one placeholder longer"
match    = [ {id = "x", kind = "Area"} ]
replace  = [ {id = "x", kind = "Area"}, {id = "y", kind = "Area"} ]
edges    = [ {a = "x", b = "y"} ]
reattach = { x = ["x", "y"] }
```

`branch` keeps every edge on `x` and adds a dead end. `crossroads` moves all
of x's edges to a new hub (`reattach = { x = ["h"] }`), which hangs two
placeholders off the way. `passage` uses a relation,
`{a = "p", b = "x", rel = "below"}`, so the floor drops after the passage.
`great_hall` uses a condition, `when = { race_scale = ">=1.4" }`, so only the
big races (ogres, giants) get it, with a way off it to a placeholder.

`shortcut` matches two finished rooms by distance and adds only an edge.
They must be exactly 3 hops apart, so the new loop is a ring of four. (At 2
hops it would be a triangle, which the driver rejects; see "The
invariants".)

```toml
[rules.shortcut]
match      = [ {id = "p", kind = "chamber"}, {id = "q", kind = "chamber"} ]
match_hops = { p_q = [3, 3] }
replace    = [ {id = "p", kind = "chamber", size = "medium"},
               {id = "q", kind = "chamber", size = "medium"} ]
edges      = [ {a = "p", b = "q"} ]
reattach   = { p = ["p"], q = ["q"] }
```

The recipe has four stages: a short main path (share 0.12), side rooms
(0.45), loops (0.1), then `Finish` on `"rest"`. Finish mixes the finishing
rules (`finish`, `finish_large`) with growth rules, including three (`split`,
`annex`, `deepen`) that grow from finished rooms. The traps below explain
why.

## Worked example: the great hall as a hub (step 411)

A raced zone's size mix draws its huge rooms at the top of the footprint
band, so its great hall is the deep end or a huge cave. Grown as the base
sets first wrote them, that hall had one or two ways in: the deep end at the
end of the way, the cave in line on it. The placement keeps each link on the
wall it started on, so a hall with one way in sits at the edge of the zone.
In stock, the biggest room has three or more ways in for 19 of 24 zones.

`classic_eq` gives the deep end two more ways, only for the races with a
size mix:

```toml
[rules.deep_hub]
when     = { race = ["goblin", "gnoll", "kobold", "troll", "ogre", "froglok", "lizardman", "sarnak", "giant"] }
match    = [ {id = "d", kind = "deep"} ]
replace  = [ {id = "d", kind = "deep", size = "huge"},
             {id = "l", kind = "lair", size = "small"}, {id = "y", kind = "Area"} ]
edges    = [ {a = "d", b = "l"}, {a = "d", b = "y"} ]
reattach = { d = ["d"] }
```

The deep end stops being a dead end and the side room starts one, so the
dead-end share holds. `deep_hub_large` is the same with a large side room,
weighted alike, so the size mix holds too. A third extra way would put a
door on all four walls. `cave_hub` matches only a huge cave (`size = "huge"`
on the match node) and turns it into a `hub` with a way off it, so it can't
match again. In `warren`, whose den already has two ways in, `deep_hub` adds
one way to a placeholder and is written `once = true`. The den gets a third
way and not a fourth, because a den with a door on every wall lost more of
its links to the corridor router.

Step 415 writes both `deep_hub` rules (and warren's) `first = true`. Drawn by
weight alone, the rule sometimes lost the draw until the stage's budget was
spent, and the hall kept one or two ways. The hall is also the biggest room:
the engine gives the huge room with the most links the biggest drawn
footprint, squared to its longer side (a room can't grow past its race's
band top), and keeps every other room to `HALL_LEAD` (0.64, 0.8 a side) of
its floor (`embed.crown_hall`).

A rule a `when` turns off is left out before the driver draws, so a build
without a race grows exactly the graph it grew before.

## Worked example: the `temple` layer

[`rules/topology/layers/temple.toml`](../rules/topology/layers/temple.toml)
adds a nave: a large hall in line on the way, with two small chapels off it.
It inserts a stage of its own and adds weight to a base stage:

```toml
[layer]
name = "temple"
fits = ["classic_eq"]

[[insert]]
after = "Main path"
stage = "Nave"
apply = { nave = 1 }
share = 0.05

[stages."Side rooms"]
apply = { nave = 1 }
```

The nave's `reattach = { x = ["n", "x"] }` splits the placeholder's way in
and way on between the hall and the placeholder after it. That puts the hall
in line on the way through, rather than off to one side.

## Base set or layer: a theme with a motif of its own (step 455)

A layer can only add: rules, weight on a base stage, or a stage of its own.
It can't take a loop out of `classic_eq`, cap how far a side way runs, or
change the start graph. So a theme whose layout has a shape of its own,
measured against stock, gets a base set, and its layers go on top of that.
Three themes have one:

| theme | base set | the motif | held to (30 rooms) |
|---|---|---|---|
| `tomb` | [`tomb.toml`](../rules/topology/tomb.toml) | one long way down, short dead-end crypts off it, almost no second way round | loops 0.03 to 0.08 a room, dead ends 0.27 to 0.39, nothing more than 3 links off the way |
| `mine_delve` | [`delve.toml`](../rules/topology/delve.toml) | shafts going down, one gallery off each landing, side ways that run long | 3 to 5 Level changes on the way, side ways 3 to 5 links long, loops 0.03 to 0.10 |
| `fortress` | [`fortress.toml`](../rules/topology/fortress.toml) | a gatehouse into a courtyard hub, wings round it that loop | loops 0.13 to 0.25, dead ends 0.09 to 0.20, 4 to 6 hubs, the courtyard next to the entrance |

Each file's header gives its full bands, what it grew at the tune, and why
each stage is there.
[`tests/test_theme_grammars.py`](../tests/test_theme_grammars.py) checks the
bands, and `dry-run` prints them:

```bash
python scripts/topology_rules.py dry-run tomb --theme tomb --rooms 30 --graphs 40
```

A theme with no motif of its own (a lava forge, a wizard's lair) keeps
`classic_eq` and gets its flavour from layers and wings.

### Worked example: `tomb`

`classic_eq` grows a spine, then side rooms, and its loops come from rules
that join two rooms already grown. A tomb needs the opposite: few loops, a
long way down, and every side room a short dead end. The tomb set grows in
four stages:

1. **Trunk** (share 0.14): the way down, in line. `descent` (a chamber with a
   stair down after it) carries most of the weight, so the way changes Level
   about three times at 30 rooms. `crypt_hall` puts a long hall in line with a
   crypt off each side.
2. **Ring** (share 0.16): one ring of four on the way, two from 22 rooms. It's
   the one loop the quality gate asks for at 23 rooms or more. It also puts
   rooms on the way that aren't dead ends; without them the crypts push the
   dead-end share past the gate's 0.45.
3. **Crypts** (share 0.45): two-room crypts (a hall and a small room behind it)
   off the trunk's chambers, passages and placeholders, some down a stair.
4. **Finish** (the rest): placeholders become chambers, and one-room crypts
   fill the count.

**Why the crypts stay short.** The climax is the deep end, and the layout
moves it to whichever room is farthest from the entrance
(`layout_engine.deep_to_far_end`). A crypt that ran past the vault would pull
the climax into it. So no crypt hangs off a crypt (a crypt's hall is medium,
and only one-room niches match a medium hall), there is no `deepen` rule, and
the start graph puts an antechamber before the vault, so every other room on
the way is at least two links short of it. At the tune the climax never
moved.

**What every dungeon set copies from `classic_eq`.** The entrance's `way_in`
weights, the big-race rules (`great_hall`, `deep_hub`, `deep_hub_large`,
`cave_hub`), and the chances: `hidden` 0.16 on every edge but a stair, and
`swim` 0.12 on the stairs off the way. `tests/test_theme_grammars.py` checks
that the sets agree, so change them in all of them or none. The `drop` chance
(step 457) sits on the same edges as `hidden` (never a bridge), but each set
has its own: the sets start from different graphs, so one shared chance would
drop more links in one than another. The aim is stock's 11 % of a built
zone's links, but the build's fit (headroom, grade, a stair) and the reach
rule keep few drops. Only linear reaches it (at 0.5). The others build 1 to
2 % at their shipped chances (task 1's), and 2 to 8 % at a chance of 1.

The other two sets follow the same plan. The delve's landings take one way
off, never two: a landing with two stairs and two galleries has four
corridors, and the layout then often loses a stair. The fortress's courtyard
starts with four links, the most a room can take, so nothing grows off it
later, and no stair touches a hub for the same reason.

## The loop: check, dry-run, draw

```bash
python scripts/topology_rules.py check                     # every shipped file + each theme's merged set
python scripts/topology_rules.py check path/to/my_set.toml # one file (or several)
python scripts/topology_rules.py dry-run classic_eq --graphs 50 --rooms 5-20
python scripts/topology_rules.py dry-run classic_eq --theme temple --race-scale 1.6
python scripts/topology_rules.py draw classic_eq --out output/rules/
python scripts/topology_rules.py draw classic_eq --theme temple --out output/rules/
```

`<set>` is a base set name in `rules/topology/` or a path to a `.toml` file.

1. **check** loads every file and runs every check. With no files named, it
   checks every shipped rule file: the topology sets and layers, and also the
   wall styles, room layouts, Scales, transitions, Sites and decor. It merges
   each layer onto the base sets it fits, and loads each theme's merged set.
   It prints `ok` or `FAIL` per file and exits 1 if anything failed.
2. **dry-run** grows `--graphs` graphs (default 50), with seeds counting up
   from `--seed` (default 0) and room counts cycling over `--rooms` (default
   `5-20`; a number or a range within 1 to 30). The build context is
   `--theme`, `--race-scale` (default 1.0) and `--zone-type` (default
   `dungeon`). It reports:
   - the `TopologyError` count and messages;
   - per stage, how often it was *complete* (spent its budget, or for the
     rest stage, finished the graph) or *ended early* (no legal match left);
   - each rule's application count and the share of graphs it fired in,
     plus the rules that never fired and any rule in no stage;
   - for a theme with wings, how often each wing claimed a branch (each
     graph finished as the layout engine finishes it: the climax moved to the
     far end, then the claim; see "Wing layers");
   - the shape measures (dead-end share, cycles per room, deep-end
     distance) and the size class mix, each as p10 / p50 / p90 / mean, of
     the graphs as grown;
   - the band measures `tests/test_theme_grammars.py` reads (loops per room,
     dead-end share, hubs, depth, Level changes on the route and more), with
     the climax at the far end.

   It exits 1 if any graph raised. A `when` rule that never fires may only
   need the right context (`great_hall` needs `--race-scale 1.4`).
3. **draw** writes `<set>.html` (or `<set>-<theme>.html`) with the start
   graph, the recipe as a table, a before and after diagram for every rule,
   the rules of every layer that fits, and one example graph grown at 15
   rooms (`--example-rooms`, 0 for none) and finished as the layout engine
   finishes it, its caption naming each wing's claimed rooms. Open it in a
   browser. `output/` is gitignored.

How to read a diagram: the match is on the left and the replacement on the
right. Node fill and outline show the kind; an `Area` is a dashed circle,
and the radius shows the size class. A **bold id** is the same graph node on
both sides. Each dotted "outside" stub stands for one match node's edges to
the rest of the graph. On the right, dashed lines from the stub show where
those edges go, numbered in order when they split. An orange arrowhead
points to the higher end of an `above` / `below` edge, a double tick marks
`level`, and a red bar marks `threshold`. Under each card, captions list the
`when` condition, the rooms and budget the rule adds, and notes such as
"the size written here is ignored".

### The rule editor from the viewer

**Rules** in the viewer's bar, or **Edit rules** under the Rule set picker
(which opens the picked set), opens the rules page in a new tab
(`web/src/ruleslink.ts`). Pressing either again while that tab is open takes
you back to it, so unsaved work stays. The editor's **Build in the viewer**
saves a change the loader takes, then builds in the viewer tab that opened
it: the viewer fills its Controls (a base set open in the editor becomes the
Rule set) and generates. With no viewer tab, it opens one, which reads the
saved rules as it loads.

On the GitHub Pages site, each tab runs its own in-browser Python. A save in
one tab is stored in this browser and announced to the site's other open
tabs (a `BroadcastChannel`, `web/src/browser/boot.ts`). Each tab reads the
saved edits back into its own Python (`server/browser_edits.reload_edits`),
so the viewer's next build uses a rule saved in the editor's tab with no
reload. The note under the Rule set picker says whether builds use the
site's own rules or the ones you saved in this browser (and which files). A
set you edited says "(your edit)" in the list, and the Rules button carries a
dot. A save also clears the loaders' cached reads
(`rule_schema.forget_cached_reads`), so on the local server too the next
build reads the file as saved.

### How a rule family reaches the editor

Each loader declares its rule files next to itself, as a module-level
`RULE_FAMILY` (`generators/rule_registry.py`):

```python
RULE_FAMILY = RuleFamily(
    name="materials", title="Material roles", order=90,
    files=lambda: [MATERIALS_FILE],
    check=lambda folder, name: load_materials(folder / name),
    names=_material_names,               # {"look": (...), "role": (...)}
    keys={"look": "look", "looks": "look", "role": "role", "roles": "role",
          "floor": "texture_set", "wall": "texture_set", "base": "texture_set",
          "trim": "texture_set", "cap": "texture_set"},
)
```

The editor finds every module under `generators/` that declares one, so a
new kind of rule shows up in the file list, is checked by its own loader on
every edit and can be saved, with no change to the editor.
`tests/test_rule_registry.py` fails when a TOML file under `rules/` belongs
to no family. That is how the door themes (`rules/doors/themes.toml`) and
the District lights (`rules/lights/districts.toml`) were found missing and
given checked loaders.

**Names as you type.** In the text view, inside a quoted value, the editor
offers the names that fit the key before it: `tag = "ic` offers the tags,
`looks = ["` the looks, `type = "` the room types. Tab or a click puts the
first one in, and Escape hides the list. The names come from each family's
`names` (tags, looks, roles, wings, texture sets, door models and so on) and
the shared ones (room types and kinds, themes, races, elements). `keys` says
which TOML key takes which kind of name, and a family's own keys win in its
own files (`kind` is a Feature kind in the room recipes). A new tag or look
is offered as soon as its file is saved.

The District lights are still read once when a build starts its Python, so
a saved change to them shows in a build only after the server restarts.

**A form for every family.** Every rule file opens as a form, the topology
rule sets and layers included (with the graph preview beside it, and the
Text tab for when a rule reads better written out). In a topology rule, a
node's kind picks from Area, the room kinds and the file's own `kinds`; an
edge's ends and `reattach` pick from that rule's own node ids; and a stage's
`apply` picks from the file's rule names (`rule_registry.LOCAL_KINDS`). The
room recipes and the Room Scales keep their own forms. Every other file gets
the form `web/src/autoform.ts` builds from the file's own data:

- a table is a group of fields; a table of named entries (`looks`, `roles`,
  `tags`) is a card per entry, with a box to add one by name;
- a list of tables (`[[ask]]`, `[[purpose]]`) is a card per entry, in order,
  with add, remove and move up or down;
- a list of names is a row of chips, with a pick list of the known names
  left to add;
- a name is a pick list of the names its key takes (the same names as the
  text view), with "(not set)" first; a name nobody defines is kept and
  outlined;
- a number is a number box, with a slider where the hint gives `min` and
  `max`; true or false is a yes, no or not set pick list;
- every field an entry or its siblings use is shown, the ones it lacks as
  "(not set)" rows, so you can see what can be set, as in VS Code's settings;
- each field has a "?" tooltip: the hint's `help`, else the comment above it
  in the file, else a sibling entry's comment, else the file's own field list
  (`#   name   meaning`); a `when` key takes the shared line in
  `generators/conditions.py` (`WHEN_HELP`) in every file;
- a filter box narrows the form to matching fields and entries, fields changed
  since the last save are marked, and the loader's error opens and outlines
  the field it names (`rule_schema.error_fields`).

The room recipes and Room Scales forms show the same "?" tooltips, from the
schema's `help` and the file's own field list.

**Templates: the standard for each family.** Each family's fields are
declared once, in `rules/_templates/<family>.toml`: every field its files
take, including the ones no file uses yet. The form reads it, so a field
shows (set or "(not set)") with its control and tooltip whether or not a
file has it, much as a VS Code extension declares its settings or JSON
Schema describes a file. Each field is keyed by its path pattern (`*` for
any entry's name, `[]` for any element of a list, and an optional
`file.toml:` in front):

```toml
[fields."roles.*"]
type = "table"                                   # fixed fields (map: named entries)
help = "One role: the look its rooms take"
new = { about = "", looks = [] }                 # what a new role starts as

[fields."roles.*.scope"]
type = "text"
help = "Pick once per zone or once per District"
values = ["zone", "district"]                    # a closed list

[fields."ask[].role"]
type = "text"
help = "The role the room asks for"
kind = "role"                                    # the names it offers

[fields."style.wobble_h"]
type = "number"
help = "How far a wall vertex wanders inward"
unit = "H"                                       # shown beside the box
min = 0
max = 5
marks = [[0, "straight walls"], [1.3, "a natural cave"], [5, "walls wander a lot"]]
```

`type` is text, int, number, bool, range (`[low, high]`), names, numbers,
pair (`[u, v]`, each a number or a band), table, map or list (of tables);
`int|range` takes either. `kind` or `values` give the pick list, `min`,
`max` and `step` the limits, and `label` the name shown. Every number field
has `marks`: what values along its range do, low to high. The form puts the
first and last under the slider's ends, shows the nearest one beside the box
as the value changes, and lists them all in the tooltip. `unit` is what the
field counts in:

- `H`: the race's body height, 6 world units for a human;
- `u`: world units;
- `box`: a shape's own -1 to 1 space;
- `deg`: degrees;
- `x`: a multiplier, 1 for no change;
- `weight`: against the weights beside it, and the form shows each one's
  percent of picks as you type;
- `chance` and `share`: 0 to 1, shown as a percent;
- `count` or `scale`: a 0 to 10 Scale value.

A table's fields are the ones listed under it, in the template's order. Every
pattern that matches a field adds to it, the most specific last. Write
`help` as one line on what the loader does with the field, with its unit and
range. `tests/test_rule_templates.py` fails when a rule file uses a field its
template lacks, a field with no help, or a value its type doesn't take, so a
new key goes into the template in the same change as the loader. (A family
can still pass `hints` in code, but the template wins.)

**New files.** A template's `[[new_file]]` (a `label`, the `folder` the
loader reads every file of, and the starting `text`, with `{name}` for the
file's name) puts a "+ New ..." button in the editor's list. Decor layers and
topology layers have one: a new file opens filled in, the loader already
takes it, and Save writes it. Wall styles have none, because a new wall style
also needs its transitions in `rules/rooms/transitions.toml`.

`text_only` names the files a family keeps as text (none today). The form
sends the edited data, and `rule_schema.apply_data` writes each change into
the file's text in place, arrays of tables included, so the comments stay
(`tests/test_rule_forms.py` holds this for every rule file).

### The first-visit tutorials

The viewer and the rules page each have a short tutorial (`web/src/tour.ts`)
that highlights the main controls one at a time. Each shows by itself once
per browser: a flag in `localStorage` under the page's own key
(`eq_s3d.tour.viewer.v1`, `eq_s3d.tour.rules.v1`) remembers it. The **?**
button on each page shows it again. To show a changed tutorial to everyone
once more, bump the key's version.

### The graph preview on the rules page

The rules page (`/rules.html`, on the local server and on the GitHub Pages
site) shows a **graph preview** beside a topology file's form or text. It
runs the same growth as `dry-run`, on the file as edited and not yet saved,
and redraws a moment after each edit the loader takes. An edit the loader
refuses leaves the last preview dimmed. The bar above it sets the room
count, the first seed, the race (for `when` rules) and, for a base set or a
layer, the theme.

- **What the whole set grows**: six graphs, seeds *s* to *s*+5, each
  captioned with its loops and dead-end share. "Next seeds" moves on six.
  Each is finished as the layout engine finishes a grown graph: the climax
  moved to the far end, then the theme's wings claim their branches ("Wing
  layers"). A wing's claimed rooms are ringed, and the route's sample lists
  each claim (`wings`: layer, tag, rooms).
- **One card per rule**: its before and after diagram, then **What it can
  make**: the graph just before a step where the rule fired, with every
  place it could go ringed, and up to four graphs it could make there (the
  one the grow picked, outlined, then other places). Nodes the rule didn't
  touch keep their places, so the ringed nodes are the change. For a rule
  that never fired, the card shows a place it could have gone, or why it
  didn't: it's in no stage, a `when` doesn't hold for this build, or no
  match was left.
- Putting the text cursor in a `[rules.<name>]` table opens that rule's card.

A layer is previewed merged onto its theme's base set, with cards for the
layer's own rules; `themes.toml` previews the chosen theme's merged set. The
route is `POST /api/rules/preview` (`generators/topology/preview.py`).

### What a check error looks like

Each problem is one line: file › rule or stage › field: what was found, what
was expected. The check lists every problem in the file, not just the first:

```
FAIL  classic_eq.toml: 2 problem(s)
      classic_eq.toml › set › start_nodes[2].size: found "big", expected one of tiny, small, medium, large, huge
      classic_eq.toml › recipe "Loops" › apply.rng: found a rule not in the set, expected a rule of the set (or its layers): one of annex, branch, cavern, ...
```

A build never falls back silently: a set that fails its checks fails the
build with this same report. To fix one, change exactly the field named, to
one of the values listed after "expected".

## The invariants

The driver checks these after every application. It rejects any placement
that would break one and tries another:

- **Connected.** `reattach` keeps the graph connected by construction, as
  long as every match node's outside edges go somewhere.
- **Degree at most 4.** A room opens at most one wall per side. Areas count
  toward a room's degree.
- **Loops of 4 to 5.** Every edge on a cycle lies on a cycle of 4 to 5
  nodes. Areas count as nodes, and since each becomes at least one room, a
  loop through an Area can only get longer. A ring of three is rejected,
  even through an Area. The router leaves a room through the wall facing
  the other room, so a triangle puts two of its corridors on one wall,
  where they overlap past the doorway and the build splits or drops one.
  Write loops as rings of four or five (`loop` in `classic_eq` hangs three
  rooms off the placeholder and joins them back), and give `match_hops`
  rules a minimum of 3.
- **Exact room count.** Rooms plus Areas never pass n, because each Area
  still needs a room. The last Area is never finished while the graph is
  short of n, unless some growth rule left in the recipe can grow without an
  Area.
- **Step cap.** A stage takes at most 8 times n steps. After that it raises
  `TopologyError` naming the set, the stage and the cap.

## Traps

These came up while writing `classic_eq` (task 5). Check for each one before
you run a dry-run.

- **The rest stage needs rules that grow from finished rooms.** An `Area`
  can be boxed in: at 4 connections, or on a loop of 5 that can't get
  longer. If every growth rule in the rest stage matches an `Area`, the
  stage gets stuck short of n and raises `TopologyError`. `classic_eq`'s
  `split`, `annex` and `deepen` match finished rooms, at low weights, as the
  fallback (0 failures in 1040 graphs).
- **Edge-only rules spend no budget.** A rule like `shortcut` adds no node,
  so it spends nothing. A stage made only of such rules runs until no match
  is left, or until the step cap. Put growth rules beside them, and keep
  their weights low.
- **Sizes on kept nodes are ignored.** A replacement node that reuses a
  match id with the same kind keeps its old size, whatever `size` you write
  (the format still requires one on every room node). To resize, change
  the kind or add a new node. The diagram captions such a node "kept".
- **Reattach splits by neighbour id.** The split order follows the outside
  neighbours' ids, not their position. So a rule can't choose which side of
  the path a new node takes: with `["x", "y"]`, which of the way in and the
  way on goes to `x` depends on ids. Symmetric rules (in line on the way)
  are fine, but you can't express "this side, not that side".
- **Matching is by exact kind.** There is no "any room" wildcard: to join
  any two rooms you need one rule per kind pair. `shortcut` matches only
  `chamber`s. A `size` on a match node narrows it further and never widens
  it.
- **A rule that grows from a room can fire again on it.** Nothing stops a
  rule from matching the room it just grew, until the room has 4
  connections. To grow it once, change its kind in the replacement (as
  `cave_hub` turns the cave into a `hub`), or write `once = true` (as
  warren's `deep_hub` does).
- **The match is induced.** Matched nodes must not have any edge between
  them beyond the `match_edges` you list. Two chambers that are already
  joined don't match a two-chamber pattern with no `match_edges`.
- **Shares count Areas.** A rule that adds an `Area` spends budget now for a
  room that comes later. Because of the `round(share x n)` rounding, a share
  of 0.05 gives a budget of 1 from n = 10, and 0 below that.

## Writing a new set (checklist for a person or a model)

1. Copy `classic_eq.toml` to `rules/topology/<name>.toml` and set
   `[set] name = "<name>"`.
2. Keep exactly one `entrance` in the start graph, and at least one `Area`.
3. Give every room node in `start_nodes` and `replace` a size, and give no
   `Area` a size.
4. Give every match id an entry in `reattach`.
5. End the recipe with a `"rest"` stage that holds a finishing rule, plus at
   least one growth rule that matches only room kinds.
6. Run `check` until it passes, then `dry-run` until no `TopologyError` is
   left and the measures sit where you want them, then `draw` and read the
   diagrams.
7. To use the set for a theme, add it to `themes.toml`, and add its name to
   the `fits` of each layer the theme takes. If the set is for a theme's
   motif, give it bands in `tests/test_theme_grammars.py` (see "Base set or
   layer" above).

## Wall styles

The rules above decide a dungeon's rooms and how they join. A **wall style**
decides what those rooms look like: `rules/walls/<name>.toml`, checked the
same way. Each room keeps its Box (the rectangle that placement and
corridors use) and draws its real walls inside it, so a style can never
break a layout.

```toml
[style]
name = "rough"              # must match the file's name
description = "A natural cave."
complex = "voronoi"         # how the Box divides: voronoi, grid or facet
cell_size_h = 4.0           # Cell size, in the race's body heights (not for facet)
wobble_h = 1.3              # how far each wall vertex wanders inward (optional)
fill = [0.70, 0.85]         # floor over Box, before walls wander (not for facet)
floor_relief_h = [0.0, 0.9] # how far a floor can rise
ceiling_spread = [0.1, 0.6] # how far a ceiling can fall, over the room's height
corridor_break = 0.15       # how far corridor walls come in, over its width
relief_scale_h = 5.0        # how far apart rises and falls are (optional, 5 unless set)

[shapes]                    # room kind -> shape -> weight; `default` is required
default = { blob = 2, ell = 1 }
hall = { long = 3, blob = 1 }

[look]                      # theme (the theme's own textures) or rock
wall = "rock"
floor = "rock"
ceiling = "rock"
```

A room takes its shape from the style of the finish it drew, and its walls'
picture from its dungeon's look or its theme. One case changes the shape: a
room that drew `built` and will wear raw rock, earth or ice is shaped as `hewn`
(at hewn's built end), with hewn's shapes, floor and roof, so a cave is never a
mason's box (step 505). Its corridors still go by the finish it drew. A room
whose walls are laid keeps the style it drew, and so does every room of a plan
that names one style for the whole zone.

A shipped style also gives the Finish band it serves (`finish = [0, 3]` in
`[style]`) and how its numbers move across that band (`[tune]`; see
"Scales"). One style may add a `[tunnel]` table, which says how its
corridors wind (`rough` has it).

A style may also add a `[relief]` table, which says which of its walls are
natural and how far they lean into their room or corridor. `rough` and `hewn`
have it. `built` doesn't, so its walls stay upright.

```toml
[relief]
materials = ["cave_rock", "earth", "ice"]   # the texture families that lean
depth_h = [0.12, 0.5]       # how far a point of the wall comes in, in body heights
knee = [0.4, 0.6]           # where up a wall it breaks, over the wall's height
knee_from_h = 1.5           # a wall piece shorter than this has no break
max_lean = 11               # the most a facet leans off upright, in degrees
foot_lean = 5.5             # the most a facet that starts at the floor leans
```

Every field is required. A wall whose texture is of any other family (a hewn
room's dressed stone) stays flat. The families are the ones in
[`styles/texture_recipes.json`](../styles/texture_recipes.json). `max_lean`
must be under 11.5 degrees, since a face that leans further isn't read as a
wall, and `foot_lean` can't be more than `max_lean`. The builder doesn't read
this table yet: that is
[step 488](pillars/P-5-look-and-feel/slices/S-488-rough-walls/requirements.md).

| Complex | Draws |
|---|---|
| `voronoi` | Irregular Cells. With `wobble_h`, no wall keeps to the Box's side. |
| `facet` | Hewn: a few long walls, each square corner cut at an uneven angle. The shape's template sets which corners and how deep (see "Shape templates"). |
| `grid` | Square Cells with cuttable corners: wings, crosses and cut corners, walls on the grid. |

| Shape | Means |
|---|---|
| `rect` | The plain Box. |
| `blob` | Grows evenly from the middle. |
| `cut` | Loses its corners first. |
| `long` | Grows along the Box's long side: a gallery. |
| `ell` | Two arms. |
| `cross` | Four arms. |
| `bone` | A dog bone: two chambers at the ends of the long side and a wide neck between; each end drawn its own size. |
| `tee` | A T: a bar along one long side and a stem to the other. |
| `clover` | Three round lobes about a middle. |

### Shape templates

Every shape but `rect` is a template in `rules/shapes/` (`templates.toml`
holds all eight; any other `.toml` file there adds more). A template is a few
simple parts (a round ellipse, a diamond, a capsule along an axis, a
rectangle) laid on the Box's own coordinates, with the Box running from -1
to 1 each way. The file's own header lists every field.

Any number in a part may be a band, `[low, high]`, so no two rooms of a shape
come out alike. Each room draws every band on its own, from its own seed: a
dog bone written with `radii = [[0.45, 0.7], [0.6, 0.9]]` at each end gets
two ends of different sizes, and the same room draws the same ones again. A
capsule whose two ends are written alike along an axis draws that number
once, so the capsule stays on its axis. The loader refuses a band whose low
is above its high, and a part narrower than its `min_width_h` at any end of
its bands (on the smallest Box, 8 H a side, cut to the Box). A template with
no bands draws exactly as before. To check a banded template, run the shape
contract at its band corners (`ShapeTemplate.corners`: every band at its low
end and its high).

A template added in a file there becomes a shape everywhere, with no code
change: a wall style's `[shapes]` can weigh it and a rule can fix a room to
it with `shape`, since both read their list of shapes from these files.
Check a new one by drawing it (`draw-walls`) and running the shape contract
over it (`tests/test_outline_contract.py`).

How each complex draws a template:

| Complex | Draws |
|---|---|
| `voronoi`, `grid` | Cells join the floor nearest the parts first, so the floor grows into the parts' shape. |
| `facet` | With `facet.outline = "parts"` (the default), the parts' outline itself, each square corner cut by the `facet` shares of the walls beside it: a T drawn hewn is a T. With `"box"` (today's first five), the Box with its four corners cut by shares of its sides. |

A door on a side the template leaves empty still opens onto the floor: its
own way runs to the room's middle, a corridor's width and a body more
across, and the rest of that side stays wall.

To see what a style draws without building a zone:

```bash
python scripts/topology_rules.py check rules/walls/rough.toml
python scripts/topology_rules.py draw-walls --out output/rules/
```

The numbers behind the shipped styles are in the room walls spec's design,
finding 1 (`scripts/wall_survey.py` measures them).

## Room layouts

The rules decide the rooms, and the wall styles their shapes.
`rules/rooms/layouts.toml` decides what stands in them, checked the same way.
A room takes its room type's recipe, else its kind's, else the default.
Every room type must have one (`features = []` counts as a recipe).

```toml
[types.throne]
features = [ { kind = "dais", at = "far_end", poi = "boss" },
             { kind = "plinth", at = "on_dais", height_h = 1 },
             { kind = "pillar", at = "rows", spacing_h = 8 } ]
```

| Field | Means |
|---|---|
| `kind` | `pillar` (floor to ceiling), `plinth`, `boulder` or `dais` (a raised floor you walk onto), or a cut into the floor: `sunken` (a sunken floor with steps down one side) or `pit` (a pit with a ramp out) |
| `at` | `centre`, `far_end`, `ring`, `rows`, `corners`, `along_wall`, `scatter`, `on_dais` |
| `count` | how many: a number or `[low, high]`; an arrangement may place fewer |
| `side_h`, `height_h`, `spacing_h` | across, over the floor (a dais: its rise), between neighbours, in body heights |
| `radius` | a ring, as a share of the room's short side |
| `share` | a dais's floor, as a share of the room's |
| `chance` | how likely this line is at all |
| `themes` | the themes the line holds in (any theme when not set) |
| `stage` | a dais: how likely it is a stage, as in a playhouse. A stage runs wall to wall across the end of the room furthest from its doors, with its steps across its whole front. Where no end can hold one (its floor isn't one piece, or a door's way runs through it), it's a dais as before |
| `aisle` | a dais: how likely it is a sunken aisle, as in a nave, tried before a stage. The room's middle walkway stays at the floor, running through the doors on the end walls that hold the most, and at least a third of the room across. The floor along both its sides rises as the dais, wall to wall, and steps down into the walkway along each side's whole front. A door in a side wall keeps its way down to the walkway, cutting that side in two. Where a side has no floor deep enough (an end door near a corner), it's a stage or a dais as before |
| `poi` | a point of interest it carries: `boss`, `treasure`, `altar`, `guard`, `ambush`, `view` |
| `by` | the Scale that moves this line (`structure` unless named, or `clutter`): a room's value of 5 is the line as written, 0 nothing, 10 twice as much |
| `from` | the line is there only from this value of its Scale up |

A recipe doesn't know how large the room is, so a hall can be left one empty
box: its lines roll out, don't fit, or were never there (a passage). So a floor
that still has a wide bare circle, clear of walls, pools and Features, takes
pillars: over 5 body heights in radius, two or four in line in a built or hewn
hall; over 4.5 in a rough room, a rock column. A room counts as rough here when
its finish is rough or its wall is raw rock, earth or ice. Where such a room is
a mess (clutter 5 or more), half of what it takes is a fallen rock instead of a
column. No added pillar stands round the room's lamp. A room drawn at structure
0 takes none, and stays bare. The room's record in the sidecar says how many it
took (`bare_pillars`).

Two rules hold for every solid, the recipe's and these. No pillar, block or
boulder stands within 4.2 body heights straight ahead of a doorway where it
covers a quarter of the doorway's width or more (what stands on a platform is
let off), and a ring of pillars is turned to where the most of them can stand.
In a room whose wall is raw rock, earth or ice every pillar is an uneven
column, whatever finish the room drew; blocks, boulders and platforms keep the
room's form.

A dais says a room matters, so it is decided before the room's size. The
layout makes each room a dais room at the odds of its likeliest dais line
(over every recipe it may take once typed), and sizes it at the top of its
race's bands (at least a large room's footprint, the band's top height; the
great hall stays the biggest). A dais room is then typed to the type nearest
its depth's whose recipe has a dais line, and puts its dais up: in the form
its line draws, else any other form the line may take (a stage, an aisle, a
smaller dais), so it never stands big and bare. No other room puts one up.

Lines in a top-level `[clutter]` table go on every room's recipe. That's how
a fresh dig gets loose boulders and a temple doesn't, with no change to
either's own recipe.

The way through always stays clear. A spot in the way is dropped and
recorded in the sidecar, so a recipe can ask for more than a small room can
hold. Stock rooms are mostly bare of solids, and their furniture is placed
objects, which a later step handles. So keep ordinary rooms simple, and let
named ones stand out. To see what a recipe draws without building a zone:

```bash
python scripts/topology_rules.py check rules/rooms/layouts.toml
python scripts/topology_rules.py draw-rooms --out output/rules/
```

## Scales

`rules/rooms/scales.toml` says what a room is like, on three Scales from 0 to
10. **Finish** runs from raw rock to dressed stone, **structure** is how much
is built into a room, and **clutter** is how much lies about. A value's
chance is its weight over the sum, so a room type or race gives a tendency
and rooms still vary.

```toml
[races.ogre]
finish = { peak = 2, spread = 2 }           # the shorthand: a bell, 1 at the peak, low past the spread
clutter = [0, 0, 0, 1, 1, 2, 3, 3, 3, 2, 1] # or all eleven weights

[overlays.reclaimed]                        # a tidier race took it over
clutter = { peak = 1, spread = 1, override = true }
```

A room multiplies its layers, least specific first: `default`, `races`,
`themes`, `overlays`, `kinds`, `types`, `wings`. So layers blend: two bells
meet between their peaks, and a value any layer writes as 0 is out. A bell
never reaches 0, so only the eleven numbers can rule a value out.
`override = true` replaces everything less specific. If written zeros leave
every value at 0, the most specific layer decides, and the build goes on. A
room's finish is its wall style: each file in `rules/walls/` says which band
it takes (`finish = [0, 3]`) and how its numbers move across it (`[tune]`).
`[default]` must name all three Scales, and `coherence`, 0 to 10, how
strongly a room leans toward its neighbours. A base set can change it with
`[set] coherence = { finish = 7 }`. Check the file with
`python scripts/topology_rules.py check rules/rooms/scales.toml`.

**Conditional layers.** A `[[when]]` table is a layer that applies only where
its `when` holds. It tests the same room facts as any other rule file:
`theme`, `race`, `zone_type`, `element`, `kind`, `type` (the room type),
`tag` and `wing`. Matching layers come after the named ones, fewest
conditions first, so the most specific counts most. The `[[when]]` tables go
after every other table. The rules page's Scales form edits the tables above
them and keeps them as written, so edit them in the text box. The shipped
ones set how each wing's rooms are kept (a crypt is built and bare, the
workings rough and strewn) and a few pairings (a dragon's lair left raw, a
troll garrison filthy).

```toml
[[when]]
when = { tag = "ice" }                      # every ice room is a little tidier
clutter = { peak = 2, spread = 2 }

[[when]]
when = { tag = "ice", type = "barracks" }   # and an ice barracks more so
clutter = { peak = 1, spread = 1 }
```

**Wings** are how rules make a place that hangs together. A node in a rule's
`replace` can name a table of `[wings]`, and whatever that placeholder grows
into inherits it. Rooms lean only within their wing, so the edge stays hard:

```toml
[rules.masonry_wing]
match    = [ {id = "x", kind = "Area"} ]
replace  = [ {id = "x", kind = "Area"}, {id = "w", kind = "Area", wing = "masonry"} ]
edges    = [ {a = "x", b = "w"} ]
reattach = { x = ["x"] }
```

**Tags** mark what a part of the zone is, where a wing only says how it is
finished. A node in a rule's `replace` can carry `tags = ["flooded"]`, using
names declared in `rules/tags/tags.toml`. A new node takes every matched
node's tags, and a kept node keeps its own and adds the rule's, so a tag set
on a placeholder spreads to everything that grows from it. A `match` node
with `tags` matches only nodes that carry them all, so a rule can grow only
inside a tagged part:

```toml
[rules.flooded_wing]
match    = [ {id = "x", kind = "Area"} ]
replace  = [ {id = "x", kind = "Area"}, {id = "w", kind = "Area", tags = ["flooded"]} ]
edges    = [ {a = "x", b = "w"} ]
reattach = { x = ["x"] }

[rules.wet_cellar]
match    = [ {id = "x", kind = "Area", tags = ["flooded"]} ]
replace  = [ {id = "x", kind = "lair", size = "large"} ]
reattach = { x = ["x"] }
```

A built room's tags are its node's plus what its zone, District and wing
imply (`implied_by` in `rules/tags/tags.toml`: an ice keep's rooms are
`ice`), and a tag can imply others (`flooded` implies `water`). The room type
still decides what a room needs; a tag with a `filter` decides which models
may fill it (`docs/DECOR_RULES.md`, "Tags filter the models").

**Material roles** (`rules/materials/materials.toml`) give a room a floor and
wall of its own where it asks for one. A zone's theme or element and a
District's Purpose still give most rooms their materials, one stone for the
whole keep. A room changes only in this order:

1. its graph node's own `look` (a replace node's `look = "pale_marble"`: a
   one-off that what grows from it doesn't inherit);
2. else a role that an `[[ask]]` on its tags gives it (an iced room asks
   for frozen stone);
3. else a role that an `[[ask]]` on its room type, kind or race gives it (a
   throne room asks for polished stone);
4. else its District's and zone's materials stand.

A **role** says what a room needs; its `looks` are the textures that can fill
it, and `[[roles.<name>.by]]` entries give other choices by theme, race,
zone type or element. The choice is made **once per zone** (or once per
District with `scope = "district"`) from the zone's seed. So every iced
room in a keep takes the same frozen stone, whichever of the choices it is, and
the next zone may take another. A **look** names a texture set of
`styles/texture_recipes.json` for each surface
(`floor = "craft_pale_grey_marble"`), or a palette
(`{ color = [r, g, b], about = "..." }`), or copies a theme's
(`like = "ice_keep"`). A surface it leaves out keeps what the room had. The
ceiling stays the shared rock.

```toml
[looks.pale_marble]
floor = "craft_pale_grey_marble"

[roles.polished]
about = "smooth dressed stone: a bath, a sanctum"
looks = ["pale_marble", "black_marble"]

[[roles.polished.by]]
when = { theme = "temple" }
looks = ["sandstone"]

[[ask]]
when = { type = "throne" }
floor = "polished"

[[ask]]
when = { tag = "ice" }
role = "frozen"
```

A tag counts here only when a room carries it beyond its zone and District,
so a whole ice keep keeps its own ice. Of the asks that hold, one that tests
a tag beats one that doesn't, then the one with the most conditions wins,
then the first written.

**Room purposes** turn a kind into a room type, in
`rules/rooms/purposes.toml`. Each theme's `[purposes.<theme>]` gives its
entrance, climax and hub types, its depth `arc`, its default `tint` and
`kinds = { chamber = ["barracks", "armory"] }`: a kind's types, sampled by
depth (shallow rooms take the first). A `[[purpose]]` entry changes one
kind's types wherever its `when` holds, for any theme, so a race or a tag can
change what rooms become without a new theme:

```toml
[[purpose]]
when  = { race = "kobold", kind = "lair" }
types = ["prison_cell", "storeroom"]

[[purpose]]
when  = { tag = "flooded", kind = "chamber" }
types = ["flooded_gallery", "sump"]
```

`when` may test `theme`, `race`, `element`, `kind` (required) and `tag` (the
room's tags), each a name or a list of names. The entry with the most
conditions wins, and a tie goes to the one written last. The shipped file has
entries by race (a kobold lair is a warren, cells or stores), by wing tag (a
crypt's chambers are ossuaries and rite rooms) and a few pairings. The cells
and treasuries come last, so a cell block inside another wing stays cells.
It has no race-and-theme chamber entries on purpose: three conditions would
outrank a wing's tag, so a froglok's flooded wing would turn into barracks.
Check the file with the rules page or `python -c "from generators.purposes import
load_purposes; load_purposes()"`.

## Transitions

`rules/rooms/transitions.toml` chooses what stands in a corridor between two
rooms' wall styles.

```toml
[pairs.built_rough]
forms = { seam = 4, frame = 2, breach = 1, none = 1 }

[pairs.same]
forms = { none = 9, frame = 1 }

[types.vault]
forms = { frame = 4, breach = 0.2 }
door = true
```

| Form | What it is |
|---|---|
| `none` | a plain opening: the corridor is the rougher room's all the way |
| `seam` | the corridor's look and walls change at one clean line, on a flat or ramp leg |
| `frame` | a doorway built for a door: jambs and a lintel in the theme's doorway material (`rules/doors/themes.toml` `[doorways]`), at the seam or a door, with a Door_Spot in the sidecar |
| `breach` | the rougher corridor runs up to the finer room, and the opening is broken |

Every two styles need a pair, written either way round, and `same` covers
two rooms of one style. `[types.<room type>]` and `[kinds.<room kind>]`
multiply in, once for each end room: its type's table if it has one, else
its kind's.

A frame stands only where a door is meant (step 428). A frame the weights
draw stays only where an end room's table (its type's, else its kind's) says
`door = true`, as its Door_Spot. Anywhere else it is a plain opening flush
with the wall. A Gate never frames its corridor.

A form that can't stand gives way, and `layout.transitions` keeps what was
`asked`. A frame or breach too big for the corridor becomes a seam (or none,
between rooms of one style), and a stair or bridge has no seam, so its
change stands at a door. No door goes in the mesh. A Door_Spot is where the
SQL export can hang one, and the map draws a bar there.
