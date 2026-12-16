# Design — S-372 Rule features (roadmap step 372)

Written at master `4a531796`. Verify against the code before working a task.
Requirements: [S-372-Req-1](requirements.md#s-372-req-1), [S-372-Req-2](requirements.md#s-372-req-2).
Tasks: [`tasks.md`](tasks.md). Open items: [P-7-162](../../OPEN.md#p-7-162), [P-7-161](../../OPEN.md#p-7-161).

The user, 2026-12-08: "i would expect us to use the graph rewrite to generate the actual nodes
and the room type, like for example a temple. we could then determine that since the dungeon is
lava themed, and there is an open room, it has some % chance to have different features".

And on bridges ([P-7-161](../../OPEN.md#p-7-161)): "bridges going over any body of liquid
should be in areas where the liquid is the primary surface".

This step is a design only. It changes no generator code. Building it is the next step, once
the user approves this.

## In short

> **Answered 2026-12-16** ([archive Decision 5](archive.md#decisions)): a room's type comes from
> `rules/rooms/purposes.toml` (kind, theme, race and the node's tags), not from a `type` or
> `types` on the rewrite node, and `purposes.toml` takes the place of `rules/rooms/types.toml`
> below. A rule that wants a particular room tags its node; a purpose entry keyed on that tag
> names the type. Read `type`/`types` below as that tag and purpose pair.

- **Two layers, split by what a feature changes.** This is the lead's proposal; the user is
  weighing it (open question 1).
  - **The graph rewrite** decides how rooms connect and how you move between them: node kinds,
    node **Room_Types**, and edge tags. A liquid room crossed only by a bridge, a water column
    between Levels, a hidden wall, a breach and the entryway are graph things, because the
    solvability invariant must be checked when the graph is rewritten.
  - **The recipe** (one feature table keyed by Room_Type) decides what is inside one room and
    leaves the way through clear: pillars, daises, sunken floors, pits, basins and pools,
    cracks, a lava or water pool you walk round.
  - **The link:** a rule names a type, and that type's recipe carries the matching dressing.
    A `lava_crossing` rule makes a `lava_hall` room; `lava_hall`'s recipe is a lava floor with
    the bridge on the path.
  - **Decor** stays its own layer, after both (top down).
- A rewrite rule's replacement node may name its type: `type = "shrine"`, or a weighted pool,
  `types = { shrine = 2, ossuary = 1 }`.
- What code decides today about types moves to `rules/rooms/types.toml`: each theme's
  entrance, hub and climax types, its arc, its tint, and its kind-to-type map.
- The recipe is `rules/rooms/features.toml`: today's `rules/rooms/layouts.toml`, keyed by
  Room_Type as now, with more conditions (race, tint, open, size, doors) and more feature kinds
  (every pool, crack, island and lavafall).
- Every recipe draw keeps its stream through the move, so a build with unchanged weights is
  the same build, byte for byte. That is how "the same weights give the same spread" is held:
  by `record_rooms --check` and the goldens not moving. The graph features change their draws
  when they move into rules, so a spread test per theme holds them instead.

## Today: where each choice is made

The survey ([`scripts/rule_feature_survey.py`](../../../../../scripts/rule_feature_survey.py),
`python scripts/rule_feature_survey.py --seeds 1-40`) draws 40 zones per theme the way a
generate does (graph layout, 16 rooms, moderate verticality, Features `normal`, Hidden walls
`few`, no Districts, spec only). It counts 640 rooms per theme. Its output is in
`F:\Dev Projects\eq_s3d-scratch\s372\` (`summary.md`, `rooms.csv`, `corridors.csv`). All 480
zones drew.

### Room types

| What | Where it is chosen | How it is drawn |
|---|---|---|
| Node kind (`entrance`, `passage`, `chamber`, `hall`, `lair`, `hub`, `deep`) | the rewrite rules, [`rules/topology/`](../../../../../rules/topology/README.md), run by [`generators/topology/rewrite.py`](../../../../../generators/topology/rewrite.py) | the grow's rng, by rule weight |
| Type of a room with a kind | [`generators/semantics.py`](../../../../../generators/semantics.py) `kind_types` and `_THEME_KIND_TYPES` | `_pick_by_depth`: the kind's list sampled by graph depth, with a jitter of -1, 0, 0 or +1 drawn from the layout's rng |
| Type of a room with no kind (classic layout) | `ARCHETYPES` arcs, `_type_for_room` | entrance, hub and climax by role; the rest by depth, as above |
| Type in a District | `_label_districted` | the District's Purpose, by in-District depth |
| Planner's type | `label_rooms(overrides=...)` | wins over all of the above |
| A type's shape, light, props and own region (`region = "lava"` on a forge) | `ROOM_TYPES` | fixed per type |

Today's type mix (share of rooms), for the spread tests to hold:

| theme | types |
|---|---|
| fortress | storeroom 28, armory 24, barracks 16, guard_post 14, gatehouse 6, throne 6, battle_arena 4, prison_cell 2 |
| war_city | shrine 24, armory 23, battle_arena 15, barracks 13, guard_post 7, gatehouse 6, throne 6, prison_cell 4, storeroom 2 |
| warren | warren 30, storeroom 30, collapsed_gallery 27, entry_hall 6, throne 6 |
| temple | shrine 34, sacrifice_chamber 24, ossuary 20, ritual_chamber 8, entry_hall 6, inner_sanctum 6, passage 2 |
| tomb | ritual_chamber 31, ossuary 25, collapsed_gallery 24, passage 7, entry_hall 6, vault 6 |
| wizard_lair | summoning_hall 31, storeroom 27, laboratory 20, passage 7, entry_hall 6, inner_sanctum 6, prison_cell 2 |
| corrupted_sanctum | ossuary 25, shrine 24, sacrifice_chamber 24, summoning_hall 8, passage 7, entry_hall 6, inner_sanctum 6 |
| mine_delve | collapsed_gallery 34, forge 28, storeroom 17, passage 7, entry_hall 6, vault 6, sump 2 |
| sunken_ruin | flooded_gallery 27, ritual_chamber 24, ossuary 23, passage 7, entry_hall 6, inner_sanctum 6, sump 6 |
| lava_forge | forge 27, storeroom 25, armory 24, passage 7, entry_hall 6, vault 6, collapsed_gallery 4 |
| ice_keep | warren 25, ossuary 24, barracks 20, guard_post 14, gatehouse 6, dragon_lair 6, collapsed_gallery 4 |
| cave | collapsed_gallery 27, flooded_gallery 27, grotto 18, cavern 9, cave_mouth 6, crystal_grotto 6, warren 3, sump 2, passage 1 |

### Features

Every feature, where it is chosen today, today's rate, and which layer it goes to. A room
rate is the share of rooms with at least one, per theme (themes not listed: 0). A corridor
rate is the mean count per zone. **Layer**: *recipe* (the feature table), *graph* (rule
types and edge tags), *decor*, or *code* (a look or a build limit, not a choice).

| Feature | Chosen today | Rate today | Layer | Goes to |
|---|---|---|---|---|
| pillar | [`layouts.toml`](../../../../../rules/rooms/layouts.toml) | 2 (lava_forge, mine_delve) to 33 (wizard_lair) | recipe | the same lines in `features.toml` |
| plinth | `layouts.toml` | 0 (cave) to 47 (wizard_lair) | recipe | the same |
| boulder | `layouts.toml` (by type, and `[clutter]`) | 0 (wizard_lair) to 38 (mine_delve) | recipe | the same; `[clutter]` becomes `[every]` |
| dais | `layouts.toml` | 2 (mine_delve) to 20 (tomb) | recipe | the same |
| sunken floor | `layouts.toml` | 0 to 9 (tomb, wizard_lair) | recipe | the same |
| pit | `layouts.toml` | 0 to 2 (tomb, mine_delve) | recipe | the same |
| A forge's own lava | `ROOM_TYPES["forge"].region`, `semantics.settle_lava` | pool: lava_forge 18, mine_delve 22; channel: 9, 6 (forge rooms: pool 73, channel 26) | recipe | `[types.forge]` `{ kind = "lava" }` |
| Lava pool or channel | `LAVA_CHANNEL_CHANCE` 0.45, `place_lava` | as above | recipe (a look setting) | the `lava` line's `channel = 0.45` |
| A flooded room's water | `ROOM_TYPES[...].region = "water"`, `flood_levels` | flood: sunken_ruin 14, cave 10, mine_delve 1; its pool where the doors leave it dry: sunken_ruin 22, cave 24 | recipe | `{ kind = "flood" }` on flooded_gallery and sump |
| Sump slime | `SUMP_SLIME` 0.4 in sunken_ruin, mine_delve | mire: sunken_ruin 2 (sumps: 25) | recipe (a look setting) | the sump's `flood` line, `slime = 0.4`, `themes` |
| Crack (fissure) | `FLOOR_POOLS`: forge 0.4; collapsed_gallery and cavern 0.4 in lava themes; `FISSURE_COUNT` 1-3 | lava_forge 11, mine_delve 5 (forge rooms: 27) | recipe | `fissure` lines, `group = "floor"` |
| Water pool, basin, slime | `FLOOR_POOLS`: shrine, inner_sanctum, ossuary, grotto, crystal_grotto, warren | pool: temple 8, corrupted_sanctum 7, war_city 4; basin: corrupted_sanctum 6, temple 5; slime: corrupted_sanctum 4, warren 3, ice_keep 3 | recipe | `pool`, `basin`, `slime` lines, `group = "floor"`, with `themes` |
| Island and its footbridge | `ISLAND_ROOMS`, `ISLAND_THEMES`, `ISLAND_CHANCE` 0.3 | lava_forge 1 (forge rooms: 2) | recipe | `island` line, `in = "lava"`, forge and vault, `themes = ["lava_forge"]` |
| Lavafall | `LAVAFALL_CHANCE` 0.5, forge only | lava_forge 9, mine_delve 12 (forge rooms: 39) | recipe | `lavafall` line, `in = "lava"`, on forge |
| Straight cut | `STRAIGHT_CUT_RACES` giant, `STRAIGHT_CUT_ROOMS` forge | not drawn: no giant zones in the survey | recipe | a forge `lava` line with `races = ["giant"]`, `straight = true` |
| Channel under a corridor Bridge | `CHANNEL_BRIDGE_CHANCE` 0.6 | bridge over lava: lava_forge 2, mine_delve 1 | graph | dropped, or a `lava_crossing` (open question 4) |
| A liquid room crossed only by a bridge | nothing yet | 0 | graph | NEW: the `lava_crossing` rule and the `lava_hall` type |
| Water column (stair built as a swim) | `shafts.SHAFT_SHARE` 37/606, `layout._choose_shafts` | 0.15 (temple) to 0.28 (cave) per zone | graph | a `swim` tag on a vertical edge |
| Seep or stream feeding a column | `shafts.feed_of`: by the stairwell's shape, no draw | follows each column | code | stays: it follows the geometry |
| Hidden wall, back door | `HIDDEN_SHARES` by control and place, `ONE_WAY_SHARE` 50/120, `layout._place_hidden_walls` | at `few`: 0.57 to 0.65 per zone (secret, shortcut; climax in warren and cave) | graph | a `hidden` tag on an edge |
| Breach | `transitions.breach_hosts`: every cross-District edge but the Threshold in an intrusion zone, no draw | not surveyed (no Districts) | graph | a `breach` tag on a District-boundary edge |
| Entryway | `layout._add_entryway`: every dungeon, Z or L 1:1 | 1.00 per zone; warren 0.45 and cave 0.62 (no room for it) | graph | a `way_in` on the entrance node |
| Corridor Bridge over a lower room | `layout._mark_bridges`: every corridor that can, no draw | 0.12 (cave) to 0.47 per zone | graph | already the `bridge` edge tag (step 7) |
| Drop | `layout` `:drops` | 0 at moderate | graph | already vertical edges; out of this step |
| Pool outline, crack shape | `BUILT_RECT_CHANCE`, `DUG_POINTS`, `FISSURE_SEGMENTS`, `FISSURE_FORK_CHANCE` | per pool | code | stays: a look, not a choice |
| Stalactite, stalagmite (decor) | already rule data: [`rules/decor/layers/cave.toml`](../../../../../rules/decor/layers/cave.toml) | decor is off by default; not surveyed | decor | stays in decor, after both layers |

**Open and tight rooms.** At a short side of 12 H, 38 % of rooms are open (34 % in a cave, 41 %
in a warren). Open rooms already take more of what needs floor: in a fortress 55 % of open
rooms have a plinth against 18 % of tight ones; in a lava forge 14 % of open rooms have a lava
channel against 6 %. Size class alone splits less well: a large room's short side runs 9.4 to
23.4 H (p10 to p90), the same as a medium's lower half.

## The schema

### 1. A rewrite rule names the type

A replacement node (and a start node) takes one of two new fields:

| field | what |
|---|---|
| `type` | one Room_Type, from `ROOM_TYPES`: `type = "shrine"` |
| `types` | a weighted pool: `types = { shrine = 2, ossuary = 1 }`, weights above 0. Or a list, `types = ["passage", "shrine", "ossuary"]`, which is sampled by graph depth with today's jitter (shallow rooms take the first) |

Both are checked on load: every name is a Room_Type, never both fields on one node, never on
an `Area`. Match nodes take neither.

- **Kept nodes.** As with `size` and `shape`: a replacement that reuses a match id and keeps
  its kind keeps its type too; one whose kind changes takes the replacement's.
- **Not on an `Area`.** A `wing` passes down from an `Area`; a type does not, since an `Area`
  grows into rooms of many kinds.
- **It is resolved late.** The node carries its type or pool to the room (the layout's room
  record gets `type` or `types` beside `kind`, `size` and `wing`). The pool is drawn when
  rooms are labelled, from the room's own stream (`type:<seed>:<room id>`), not when the graph
  grows. So naming a type never moves a grow draw.
- **Precedence** when a room is labelled: the planner's override, then the node's `type` or
  `types`, then the theme's kind map (`types.toml`), then the theme's arc. That is today's
  order with one new step in it.

A base set serves many themes, so a `type` written in `classic_eq.toml` would name the same
type in every theme. Types therefore belong in **layers** (one theme each, like
[`layers/temple.toml`](../../../../../rules/topology/layers/temple.toml)) or in rules with
`when = { theme = ... }`. The checker warns on a `type` in a base set's rule with no `theme`
condition.

### 2. Each theme's types move to `rules/rooms/types.toml`

Today's `ARCHETYPES` and `_THEME_KIND_TYPES` become data, one table per theme:

```toml
[themes.lava_forge]
tint     = "lava"
entrance = "entry_hall"
hub      = "forge"
climax   = "vault"
arc      = ["passage", "forge", "storeroom", "armory", "collapsed_gallery"]

[themes.lava_forge.kinds]
passage = ["passage"]
chamber = ["forge", "storeroom", "armory"]     # a list: by depth, today's draw
lair    = ["storeroom", "collapsed_gallery"]
hall    = ["forge"]
```

A list keeps today's depth draw, from the same rng, in the same order, so the move changes no
build. A table (`chamber = { forge = 2, armory = 1 }`) is a weighted pool instead, drawn from
the room's own stream, so it moves no other draw. `ROOM_TYPES` (each type's shape, light and
props) stays in code in this step; moving it is a follow-up. A new type such as `lava_hall`
is a `ROOM_TYPES` entry until then.

### 3. The graph layer: edge tags and the solvability check

Anything that changes how rooms connect, or how a player moves between them, is a node type or
an edge tag that a rule writes. The grow's checks already run on every rewrite (connected, at
most 4 connections, no loop over 5); the solvability invariant joins them for these tags.

| tag or field | on | what it makes | the check at rewrite |
|---|---|---|---|
| `crossing` | the edges into and out of a liquid room | the room's doors are joined by a bridge over its liquid, the only path through | the liquid room has its crossing edges, two or three |
| `swim` | a vertical edge (`rel = "above"` or `"below"`) | a water column instead of the stair | never the only way to the deep end, or to a room a lock needs, both ways |
| `hidden` | an edge | a hidden wall (`place` from its position: secret, shortcut, climax, link, drop) | never the only way, but behind a secret room's panel; a shortcut's way round at least 3 times its step |
| `breach` | a District-boundary edge | a breach (today every such edge but the Threshold) | the Threshold stays a plain edge |
| `way_in` | the entrance node: `way_in = { z = 1, l = 1 }` | the entryway's shape | none: it is a dead end off the entrance |

The step-7 `bridge` tag already means a corridor Bridge over a lower room, so the liquid
crossing takes the new name `crossing`, not `bridge`.

**Chance is rule weight.** A rule that tags an edge competes with the stage's other rules by
weight, as every rule does. The plan's controls scale those weights as Verticality scales the
vertical rules today: Hidden walls `none` sets the `hidden` rules' weight to 0, `few` and
`many` to the weights that give today's rates. A `when` condition gates a rule by theme, race
or tint.

**The layout builds what the graph asks, where it fits.** A tagged edge whose corridor can't
take it (no Switchback for a column, no clear doorway for a panel) is built plain and the
sidecar notes it, as `_place_hidden_walls` and `_choose_shafts` skip a misfit today. The
abstract check at rewrite says the tag is safe; the layout's own checks (`hidden_ways`, the
shaft's `ways`) stay as a second guard, since a misfit can only remove a tag, never add one.

### 4. The recipe layer: `rules/rooms/features.toml`

The file is today's [`rules/rooms/layouts.toml`](../../../../../rules/rooms/layouts.toml),
renamed, with its format kept. A room still takes its Room_Type's recipe, else its kind's,
else the default, then `[every]` (today's `[clutter]`). A recipe line never changes a door, a
corridor or the way through: the room keeps its ways round what it places, as today.

**More conditions on a line.** Every condition is optional. An empty or missing one holds
always. All the conditions on a line must hold; a list holds when any of its values does.

| key | holds when | read from |
|---|---|---|
| `themes` | the room's theme is one of these (today's key) | the room's District Purpose, else the zone's theme |
| `races` | the room's race is one of these | `semantics.room_race` |
| `tints` | the zone's or District's tint is one of these: `lava`, `water`, `ice` | `spec.elemental_tint` |
| `kinds` | the room's node kind is one of these (in a `[types.*]` or `[every]` recipe) | the room record |
| `roles` | the room's pacing role: `entrance`, `hub`, `standard`, `deadend`, `climax` | `room.role` |
| `open` | `true`: the room is open; `false`: it is tight | the room's short side in H |
| `size` | the room's Size_Class is one of these: `tiny` ... `huge` | the room record; a classic room's is read off its short side |
| `doors` | `[low, high]`: the room has this many doors | `geometry.room_doors` |

**Open.** A room is open when its short side is at least `open_side_h` H (its race's body
height). The file sets it once, at the top: `open_side_h = 12`. That makes about two rooms in
five open (the survey's "Open and tight rooms" above).

**More feature kinds.** `kind` takes today's six (pillar, plinth, boulder, dais, sunken, pit)
and these, each built by the code that builds it today:

| kind | what it is | built by |
|---|---|---|
| `lava` | the room's own lava pool or channel (a forge's), walked round | `semantics.place_lava` |
| `flood` | the room's own water, to its water line | `semantics._add_room_region` |
| `fissure` | a glowing crack, a step deep | `place_lava` (`fissure_` stem), `crack_path` |
| `pool` | sunk water, walked round | `place_lava` (`pool_` stem) |
| `basin` | flush water, waded | `place_lava` (`basin_` stem) |
| `slime` | slime, flush or sunk | `place_lava` (`slime_` stem) |
| `lava_floor` | NEW: lava as the room's main surface, with the bridge on the path between the doors the graph tagged `crossing` | next step; only in a room whose graph node asked for it |
| `island` | an island in the room's lava, with its footbridge | `semantics.lava_islands` |
| `lavafall` | lava falling down a doorless wall into the pool | `geometry.lavafall_path` |

`lava_floor` is a recipe kind, but it draws a bridge only along a crossing the graph already
made. A recipe can't make one on its own: a `lava_floor` line in a room with no `crossing`
edges is refused on load if its recipe's type is not made by a crossing rule, and skipped
(with a note) at build time.

`island` and `lavafall` stand in a pool, so their lines take `in = "lava"` (the pool they need).
A line whose `in` pool the room doesn't have is skipped and draws nothing.

**Groups: one of several.** A line may take `group = "<name>"`. The lines of one group draw
once, together: one number against their chances added up, so a room takes at most one of
them. This is today's `FLOOR_POOLS` rule ("a room takes at most one form besides its
Room_Type's own").

**The most specific line.** For the room's own region (`lava`, `flood`) and within a group, of
the lines of one kind that hold, only the most specific is drawn: a line of the room's own
recipe beats one of `[every]`; within one recipe, the line with the most conditions wins; on a
tie, the first. This is how `FLOOR_POOLS` reads today ("an entry with themes holds only in
them, and comes before the same form's entry for any theme"). Elsewhere every line draws, as
today, so a recipe may still stand two plinth lines.

**Look settings stay with the kind.** How a pool, crack or island is shaped (its share of the
floor, its aspect, its fork chance, a built room's rectangle chance) stays in code. A line may
set the few that are a choice of look rather than a build limit: `channel` (the chance a `lava`
is a channel, today 0.45), `straight` (a straight cut, today a giant's forge), `slime` (the
chance a `flood` is slime, today a sump's 0.4 in two themes).

**Draws.** A new line draws from its own stream, `feature:<seed>:<room id>:<line's index>`, so
adding, removing or reweighting a line never moves another line's draw. A moved line keeps the
stream it draws from today (`floor:...`, `fissures:...`, `island:...`, `lavafall:...`, the
room's `:features` stream for solids) until the last, optional step of the migration.

### 5. The order a room is typed and dressed

Top down, as the user works (area map, dungeon, rooms, decor):

1. **Grow** the graph: rules make the nodes (kinds, sizes, wings, and now types) and the edges
   (relations, and now the tags above), checking solvability as they go.
2. **Place** the graph and lay out the rooms.
3. **Label**: each room's type is resolved (planner, node, theme kind map, arc) and its shape
   bias applied, before elevation and walls, as today.
4. **Build the links** in the layout, from the tags: Bridges, drops, crossings, water columns,
   hidden walls, breaches, the entryway.
5. **Walls**: each room's Outline is drawn.
6. **Dress** each room from its recipe, in this order: its own region (`lava`, `flood`,
   `lava_floor`), its floor group (one draw), the lines in its pool (`island`, `lavafall`),
   then its cuts and solids as today. Every condition reads the room as built.
7. **Decor**, last and off by default, from [`rules/decor/`](../../../../../rules/decor/layers/README.md).

## Three worked rules

### A. A temple layer names its types

The temple's nave ([`layers/temple.toml`](../../../../../rules/topology/layers/temple.toml))
grows a hall and two chapels. Today the theme map makes the hall a sacrifice chamber or a
ritual chamber, and each chapel a shrine. With types in the rule:

```toml
[rules.nave]
description = "A large hall on the way through with two small chapels off its sides"
match    = [ {id = "x", kind = "Area"} ]
replace  = [ {id = "n",  kind = "hall", size = "large", shape = "long",
              types = { ritual_chamber = 2, sacrifice_chamber = 1 }},
             {id = "c1", kind = "lair", size = "small", type = "shrine"},
             {id = "c2", kind = "lair", size = "small", types = { shrine = 3, ossuary = 1 }},
             {id = "x",  kind = "Area"} ]
edges    = [ {a = "n", b = "c1"}, {a = "n", b = "c2"}, {a = "n", b = "x"} ]
reattach = { x = ["n", "x"] }
```

A rule can then make a room the theme map never gives, for example a temple's forge for its
bronze idols: `{id = "f", kind = "chamber", size = "medium", type = "forge"}`. The forge's lava
comes with the type, from its recipe.

### B. A lava zone's open room

The user's example: a lava-themed dungeon, an open room, some chance of different features.
In `[every]`, so it holds for any type:

```toml
[every]
features = [
  # ... today's clutter line ...
  { kind = "fissure", at = "scatter", count = [1, 3], chance = 0.25, group = "floor",
    tints = ["lava"], open = true },
  { kind = "basin",   at = "far_end", chance = 0.1, group = "floor",       # a cooling trough
    tints = ["lava"], open = true, themes = ["lava_forge"], kinds = ["chamber", "hall"] },
]
```

An open armory in a lava forge now has a 25 % chance of cracks and 10 % of a quench basin; a
tight storeroom takes neither.

### C. A lava crossing

The graph rule (in a lava layer, or `when = { tint = "lava" }`):

```toml
[rules.lava_crossing]
description = "A hall whose floor is lava, crossed by one bridge"
match       = [ {id = "a", kind = "chamber"}, {id = "b", kind = "chamber"} ]
match_edges = [ {a = "a", b = "b"} ]
replace     = [ {id = "a", kind = "chamber"},
                {id = "l", kind = "hall", size = "large", type = "lava_hall"},
                {id = "b", kind = "chamber"} ]
edges       = [ {a = "a", b = "l", tags = ["crossing"]},
                {a = "l", b = "b", tags = ["crossing"]} ]
reattach    = { a = ["a"], b = ["b"] }
```

Edge A-B becomes A-L-B. L is a new large hall typed `lava_hall`. Its recipe:

```toml
[types.lava_hall]
features = [
  { kind = "lava_floor", at = "centre" },                       # lava the main surface, the bridge on the path
  { kind = "lavafall",   in = "lava", chance = 0.5 },
  { kind = "pillar",     at = "scatter", count = [0, 2], side_h = 2, chance = 0.3 },  # rock stacks in the lava
]
```

Its chance per zone is the rule's weight in its stage. Solvability holds by construction: the
match edge's two rooms stay joined, through L.

## The lava-forge example, worked through

A `lava_forge` dungeon, 16 rooms. Its layer adds `lava_crossing` to the "Side rooms" stage at
weight 1.

**Graph.** The grow picks `lava_crossing` once: edge `room_4`-`room_9` becomes
`room_4`-`n012`-`room_9`, `n012` a large `hall` typed `lava_hall`, both new edges `crossing`.
A second stage rule could tag another edge `hidden`; the check refuses it if that edge is the
only way to the vault.

**Label.** `n012` takes `lava_hall` (its node's type beats the theme's `hall = ["forge"]`).
`room_7`, a large hall node with no type, takes `forge` from the theme map. Its short side is
15 H, so it is open; it has two doors.

**Layout.** The corridors `room_4`-`n012` and `n012`-`room_9` are built as usual. Nothing
about a crossing changes a corridor: its doors are where the corridors meet the room.

**Dress `n012`** (`lava_hall`):

1. `lava_floor`: lava over the floor, a deck `FOOTBRIDGE_H` wide and flush with the floor at
   both doors running door to door along the Spine. It is the only path through. This is
   [P-7-161](../../OPEN.md#p-7-161): the bridge stands where the liquid is the room's main
   surface.
2. `lavafall` at 0.5, into the lava from a doorless wall.
3. The rock stacks keep off the deck.

**Dress `room_7`** (`forge`):

```toml
[types.forge]
features = [
  { kind = "lava",     at = "centre" },
  { kind = "fissure",  at = "scatter", count = [1, 3], chance = 0.4, group = "floor" },
  { kind = "lavafall", in = "lava", chance = 0.5 },
  { kind = "island",   in = "lava", chance = 0.3, themes = ["lava_forge"] },
  { kind = "dais",     at = "far_end", share = 0.2, chance = 0.4 },
  { kind = "plinth",   at = "centre", side_h = 3, height_h = 1, chance = 0.8 },
]
```

1. **Its own region.** The `lava` line holds: a pool, or a channel at 45 %, walked round.
2. **Its floor group, one draw.** The group holds the forge's `fissure` 0.4 and `[every]`'s
   `fissure` 0.25 and `basin` 0.1 (rule B). The forge's fissure is the more specific, so
   `[every]`'s is dropped. One number `u` from `floor:<seed>:room_7`: under 0.4 cracks (one to
   three), 0.4 to 0.5 a quench basin, else neither. Scaled by the Features control and the
   room's `structure` Scale as today.
3. **In its pool**: a lavafall at 0.5, an island at 0.3, each from today's stream.
4. **Its cuts and solids**: the dais and the plinth, from the room's `:features` stream, as
   today. They keep off the lava.

**The walk gate.** The `lava_floor` deck is floor, so the gate walks it like any floor, and
every door is joined to every other over it (`RoomGrid.doors_stay_joined`). A bank along the
walls that no door reaches would be a pocket (`POCKET`, `analyzer.traverse.WALLED_OFF`), so the
lava runs to the walls, or leaves a ledge too narrow for a body. The next step picks one
(open question 3) and proves it with the gate.

**A corridor Bridge over a forge.** Today a corridor Bridge crossing a forge from a higher
Level has a 60 % chance of a channel under its deck (`CHANNEL_BRIDGE_CHANCE`): 2 % of a lava
forge's rooms. Seed 28's is the one P-7-161 names: the deck is far above the channel, so it
doesn't read as a bridge over lava. Under the split it is a graph matter: drop the channel, or
make such a room a `lava_hall` (open question 4).

## The migration, in small steps

Each step is one task of the build step. Steps 1 to 6 change no build: their proof is
`python scripts/record_rooms.py --check`, `python scripts/record_worlds.py --check` and the
goldens, unchanged, plus the quick tier. Steps 7 and 8 change builds on purpose and are held by
the spread tests.

1. **Rename `layouts.toml` to `features.toml`**, `[clutter]` to `[every]`. No build changes.
2. **Add the new conditions** (`races`, `tints`, `kinds`, `roles`, `open`, `size`, `doors`)
   and `open_side_h` to the loader and to `place`. No line uses them yet. Each is unit-tested
   on a hand-made room.
3. **Move the floor pools.** `FLOOR_POOLS` and `FISSURE_COUNT` become `fissure`, `pool`,
   `basin` and `slime` lines with `group = "floor"`; `floor_pool_form` reads them, drawing
   from the same `floor:` stream in the same order. Then `SUMP_SLIME`, the lava `channel`
   chance and the straight cut.
4. **Move the room's own region**: `ROOM_TYPES.region` becomes the `lava` and `flood` lines;
   `settle_lava` reads them. Then `island` and `lavafall` with `in = "lava"`.
5. **Move types**: `rules/rooms/types.toml` from `ARCHETYPES` and `_THEME_KIND_TYPES`, lists
   only, so every draw is today's.
6. **Types in rules**: `type` and `types` on rule nodes, carried to the room record, resolved
   in `label_rooms`. No shipped rule uses them yet.
7. **Graph tags**: `swim`, `hidden`, `breach` and `way_in` written by rules, with the
   solvability check at rewrite; `_choose_shafts`, `_place_hidden_walls` and `_add_entryway`
   build what the tags ask instead of drawing it. The rules' weights are set from the survey
   so each theme's rates stay inside the spread tests' bands. One tag per task.
8. **New content**: the temple layer's types (rule A), the lava zone's open-room lines (rule B),
   `lava_crossing`, `lava_hall` and `lava_floor` (rule C) with its gate proof. Re-record the
   corpus. Themes the new rules don't touch stay inside their bands; the touched themes' new
   rates are measured with the survey and recorded in the commit.
9. **Optional, later: one stream per line.** Each moved recipe line draws from its own
   `feature:...` stream. This re-records everything once; the spread tests hold it.

## The tests that hold today's spread

- **No build moves (steps 1 to 6).** `record_rooms.py --check` and `record_worlds.py --check`
  over the whole corpus (24 recordings, every type, wall style and race), and the existing
  goldens. This is the strongest proof: same weights, same zones.
- **A spread test per theme**, new in step 3, kept after. For each theme, over seeds 1-40 at
  16 rooms, spec only (about 2.5 s a zone): the share of rooms of each Room_Type, the share of
  rooms with each recipe feature, and the mean per zone of each graph feature lie within a band
  round the survey's rates above. The band is binomial (rate ± 3 standard errors at 640 rooms,
  or 40 zones), so it fails on a real change, not on noise. It is `slow`, and one module
  fixture draws the specs once for all its checks. It holds steps 7 to 9.
- **The loader's checks**, as `tests/test_room_layouts.py` has for `layouts.toml`: every type
  has a recipe, every condition's value is known, `type` names a Room_Type, no `type` on an
  `Area`, a group's chances add up to 1 or less at Features `normal`, a `lava_floor` line only
  in a type a crossing rule makes.
- **The rewrite checks**, as `tests/test_topology_rewrite.py` and `tests/test_topology_ruleset.py` have now: a
  `hidden`, `swim` or `crossing` tag the solvability check refuses is never applied, over a
  seed sweep.
- **The invariants**, unchanged: `tests/test_floor_pools.py` (every pool's rim held by the
  gate), the walk gate and the solvability tests. Step 8 adds one: a `lava_hall`'s doors are
  joined by the deck alone, and the gate passes it.

## Open questions for the user

All six answered: 2 to 6 on 2026-12-15 ([archive Decision 4](archive.md#decisions)), 1 on
2026-12-16 ([archive Decision 5](archive.md#decisions)).

1. **The split.** Graph rules decide how rooms connect and their types; recipes decide what is
   in each room; decor comes after both. Is that the line you want? (The lead's proposal,
   2026-12-08.)
2. **Open.** Is "open" the room's short side (12 H and up, about two rooms in five), or do you
   mean something else: few pillars, a high ceiling, a cave rather than a built room?
3. **The lava floor's edge.** Lava up to the walls, or a thin ledge along them that no door
   reaches?
4. **Corridor Bridges over a forge** (P-7-161). A corridor Bridge high over a forge: keep its
   channel under the deck (60 % today), drop it, or make that room a `lava_hall`?
5. **Types in base sets.** Should a type be allowed only in theme layers (as proposed), or in
   any rule with a `theme` condition too?
6. **First new content.** Rules A, B and C, or other examples you want first?
