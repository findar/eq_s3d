# Writing decor rules

This guide is for anyone who writes decor rules, whether you edit the TOML by
hand or you are a model writing a layer. It covers what the rules do, the file
format field by field, how a room finds its recipe, how the Weights blend, how
decor layers merge onto the shared file, the tomb layer as a worked example, how
to try a layer on a build, the check and draw loop, and the common traps.

The designs are
[`docs/pillars/P-5-look-and-feel/slices/S-11-room-decor/design.md`](pillars/P-5-look-and-feel/slices/S-11-room-decor/design.md)
(the recipes, step 11) and
[`docs/pillars/P-5-look-and-feel/slices/S-15-decor-rules/design.md`](pillars/P-5-look-and-feel/slices/S-15-decor-rules/design.md)
(layers, step 15). The code is in `generators/decor/`:
[`generators/decor/rules.py`](../generators/decor/rules.py) loads and checks the
files, [`generators/decor/placement.py`](../generators/decor/placement.py) places
Props from them, and [`generators/decor/catalogue.py`](../generators/decor/catalogue.py)
holds the kinds and the models' Tags, read from the asset packs. Topology rules have their own guide,
[`docs/TOPOLOGY_RULES.md`](TOPOLOGY_RULES.md).

## What decor rules do

Decor furnishes a built zone's rooms, corridors and Sites with models from
asset packs (Props). Each room is placed on its own from its RoomContext (its floor, walls,
Features and POIs), so Props never change the geometry. Each room takes, in
order:

1. Its **Dressing**: lines around each POI, chosen by the POI's purpose (a
   throne behind the boss, candles on either side of the altar).
2. Its **recipe**: the lines of its room type's recipe, else its kind's, else
   its zone type's, else the default (see "Lookup" below).
3. The **`every` lines**, which every room takes after its own: the wall lights
   and the mess.

A corridor takes its zone type's corridor recipe instead, and a Site takes its
Site kind's recipe.

A line asks for Props by **Tag**: a kind (`torch`, or a list of kinds, best
first) or a **Group** of kinds placed together. A pack's model of that kind, at
the line's Mount and in the room's Set, can fill it. The number of Props a line places is
its `count`, times its Category's **Weight** for this room, times its **Scale**,
times the **Decor control** (none, sparse, normal or dense). `chance` is how
likely the line is to appear at all. `bare` is the chance that a room takes only
its Dressing.

A **decor layer** is a small file that adds to the shared rules, or extends or
replaces an entry, for one Purpose, one race or one build, without editing
`rooms.toml`. [`rules/decor/themes.toml`](../rules/decor/themes.toml) says which
Purposes and races take which layers. (Purpose is the dungeon theme; the files
and fields still call it a theme.)

## Files

Everything is in `rules/decor/`:

| File | What it holds |
|---|---|
| `rooms.toml` | the base: recipes, Groups, Dressing, Weights, `moves`, `once` |
| `sets.toml` | which culture's models (Sets) a room takes, by race, Purpose and zone type |
| `themes.toml` | which decor layers each Purpose and race takes |
| `layers/<name>.toml` | a decor layer; [`rules/decor/layers/README.md`](../rules/decor/layers/README.md) is the short form of this guide |

Scales (`by`) are the ones in
[`rules/rooms/scales.toml`](../rules/rooms/scales.toml): `finish`, `structure`
and `clutter`.

The models are the asset packs' in `packs/`
([step 465](pillars/P-9-engineering/slices/S-465-packs/tasks.md)): each pack's
`pack.toml` names each model's kind, and [`rules/packs.toml`](../rules/packs.toml)
says what a kind is like when its pack doesn't. The recipes choose models by Tag.
How a new model should look and be built is [`PROP_STYLE.md`](PROP_STYLE.md); how detailed,
measured from EverQuest's own props, is [`PROP_BUDGETS.md`](PROP_BUDGETS.md).

## The format, field by field

### The sections of `rooms.toml`

| Section | Required | What it is |
|---|---|---|
| `[default]` | yes | the recipe of a room with no room type, kind or zone recipe |
| `[every]` | yes | lines every room takes after its own recipe (not Sites or corridors) |
| `[kinds.<room kind>]` | | a recipe by room kind (`entrance`, `chamber`, `passage`, `hub`, `lair`, `hall`, `deep`) |
| `[types.<room type>]` | | a recipe by room type (`ossuary`, `barracks`, and so on: `generators/semantics.py` ROOM_TYPES) |
| `[zones.<zone type>]` | | a recipe for a zone type's rooms with neither type nor kind (a city's) |
| `[corridors.<zone type>]` | | a zone type's corridor recipe; its lines are per 1000 u² of corridor floor |
| `[sites.<Site kind>]` | | a Site kind's recipe (camp, hut, and so on); a Site takes no `every` lines |
| `[groups.<name>]` | | Props placed together, whole or not at all |
| `[dressing.<POI purpose>]` | yes (`boss`, `treasure`, `altar`, `guard`) | lines around a POI |
| `[weights.*]` | yes (`default`, `controls`) | the Weights by Layer, described below |
| `moves` | | Category to the Scale that moves its lines: `{ debris = "clutter", furniture = "structure" }` |
| `once` | | kinds a room holds at most once: `["anvil", "forge"]` |
| `[[when]]` | | a recipe a room takes when its `when` holds, described below |

A recipe, `every` and a Dressing entry are each a table with one key, `props`,
which is a list of lines. An empty list (`props = []`) is a recipe that adds
nothing.

### A line

```toml
{ kind = ["torch", "lantern"], at = "on_wall", count = [1, 2], chance = 0.9, by = "finish", from = 3 }
```

| Field | Required | Values |
|---|---|---|
| `kind` | one of `kind`, `group` | a kind, or a list of them, best first |
| `group` | one of `kind`, `group` | a Group name; a Group stands on the floor |
| `at` | yes | room lines: `on_wall`, `ceiling` (their own Mounts); `along_wall`, `corners`, `centre`, `far_end`, `scatter`, `rows`, `by_door`, `on_dais` (floor). Dressing: `beside`, `behind`, `flank`, `round` (floor), `wall` |
| `count` | | a number or `[low, high]` (default 1), at most 12 |
| `chance` | | 0 to 1 (default 1) |
| `by` | | `finish`, `structure` or `clutter`; if you leave it out, the line takes its Category's Scale from `moves` |
| `from` | | 0 to 10: the line appears only when its Scale is at this value or higher |

The **Mount** follows from `at`. `on_wall` and `wall` ask for wall models,
`ceiling` asks for ceiling ones, a Group's `stack` asks for one that stands on
another, and the rest ask for floor models. The **Category** is the first
kind's (or the Group anchor's): light, container, furniture, hanging,
structure, debris, plant or other. A light line `on_wall` or at `corners` is
placed as one symmetric set.

### A Group

```toml
[groups.table_set]
members = [ { kind = ["table", "desk"], at = "anchor" },
            { kind = ["chair", "stool", "bench"], at = "round", count = [1, 3] },
            { kind = ["candle", "tableware", "book"], at = "stack", count = [0, 2] } ]
```

The first member is the `anchor`. The rest stand `round` it, in a `row` with
it, `beside` it, or on top of it (`stack`, a raised Mount). A member has `kind`,
`at` and an optional `count`. The Group is placed whole or not at all.

### Weights

```toml
[weights.default]                       # every Category and bare: every room starts here
light = 1
...
bare = 0.26

[weights.controls.sparse]               # the Decor control, applied on top of the blend
light = 0.6

[weights.zone_types.city]               # Layers, least specific first:
light = { value = 1.1, override = true }
[weights.races.goblin]                  #   zone_types, races, themes, (layers), kinds, types
light = 1.6
```

Each entry names some of the Categories, and `bare` (except in a control). A
value is a number of 0 or more (`bare` at most 1), or
`{ value = 3, override = true }`. A layer file may also hold `[weights.layer]`,
its own Weights (see "Layers and `mode`").

## Lookup and how the Weights blend

**Which recipe.** A room takes its room type's recipe (`types.X`), else its
kind's (`kinds.X`), else its zone type's (`zones.X`), else `default`, and then
`every`. A Site takes `sites.<kind>` alone. A corridor takes
`corridors.<zone type>` alone, drawn once for each 1000 u² of its floor; a zone
type with no corridor recipe only lights its corridors. A room type without its
own recipe falls back without any warning, so check which recipe a type takes:
`check rules/decor` says how many types have their own, and `draw-decor` lists
"takes ..." for each type.

**The Weights.** A room's Layers are the default, then its zone type's, race's
and Purpose's entries, then each decor layer's own `[weights.layer]` (in merge
order), then its room kind's and room type's entries, where they exist. For each
Category, the weight is the geometric mean of the Layers that name it, the same
blend step 9's Scales use. That means a value is weighed against the default's
1, so write the number you would want on its own, squared. A Purpose's
`debris = 2.5` gives a plain room 1.58. A vault in a tomb blends the default's
1, the tomb's 2.5 and the vault's 0.2 into 0.79. An `override = true` value
replaces every less specific Layer (a city writes its own value instead of
blending with the dungeon's). The Decor control multiplies the result, but it
doesn't move `bare`.

**Tags filter the models.** A recipe says what a room needs, and the room's
tags say which models may fill it. A room's tags come from its zone (Purpose,
race, element), its District, its wing and its topology node
([`rules/tags/tags.toml`](../rules/tags/tags.toml)). A model gets its looks from
the stock zones it is placed in (each tag's `zones`, when at least `share` of
its placements are there) or from its own line under `[models]` in that file.
Then, within each culture Set:

- a tag with `filter = "prefer"` draws models with its look first, and any other
  model when none has it;
- `"require"` takes only models with the look, so the need drops when none has
  it;
- `excludes` leaves out models with a clashing look (an ice room takes no
  fire-looked brazier).

A room with no filtering tag draws as before.

**Recipes by condition.** A `[[when]]` entry is a recipe for rooms that match
its `when`: `theme`, `race`, `zone_type`, `kind`, `type` (the room type), `tag`
and the other room facts every rule file shares. With `mode = "add"` (the
default), its lines join the room's own recipe. With `mode = "replace"`, they
stand instead of it, and the most specific matching entry wins (the one with the
most conditions, or the first written on a tie). A room type's defining set
still stands. Write a `[[when]]` entry only where a combination changes what a
room needs. Where it only changes how things look, a tag's filter already does
that. Layers can't add `[[when]]` entries yet, so they go in `rooms.toml`, after
every other table. The shipped entries add a wing's things by its tag (a
crypt's urns, a garrison's racks), replace a few rooms with a people's own way
of keeping them (a kobold warren, a lizardman ossuary, a dragon's hoard), and
change a few rooms for one Purpose (a drowned shrine, a mine's storeroom). Every
kind they ask for has a usable model at its Mount (`unmet` finds none).

```toml
[[when]]
when = { tag = "ice" }                      # every ice room adds furs
props = [ { kind = "fur_stack", at = "along_wall", count = [1, 2] } ]

[[when]]
when = { race = "kobold", type = "ossuary" } # a kobold ossuary is its own recipe
mode = "replace"
props = [ { kind = ["bone_pile", "skull"], at = "scatter", count = [3, 5] } ]
```

**The Scales.** A line's Scale (its `by`, else `moves`) at 5 leaves the line as
written. At 0 it removes the line, and at 10 it doubles it. Below `from`, the
line isn't there.

## Layers and `mode`

A layer is `rules/decor/layers/<name>.toml`: a `[layer]` header and any of the
base's sections except `default`, `moves` and `[[when]]`.

```toml
[layer]
name        = "bones"                    # the file's name
description = "Bones in the barracks, darker hubs"

[groups.bone_heap]                       # new: added
members = [ { kind = "skull", at = "anchor" }, { kind = "bones", at = "round", count = [1, 3] } ]

[types.barracks]                         # already in rooms.toml: says what to do with it
mode  = "add"
props = [ { group = "bone_heap", at = "scatter", chance = 0.5 } ]

[weights.kinds.hub]                      # new Weights entry
light = 0.5

[weights.layer]                          # the layer's own look: every room of a build taking it
debris = 1.5
```

**The layer's own Weights.** `[weights.layer]` is the look a layer gives a
build, whatever its Purpose. Every room and corridor of a build that takes the
layer gets it, blended in after the Purpose's entry (so a room kind's or type's
entry still has the last word). A Site keeps its biome's look and takes none.
These Weights belong to the layer alone, so the entry takes no `mode`, and
`rooms.toml` can't hold one. Use it for a look ("dark", "ruined"). Use
`weights.themes.<theme>` only for what a layer should add to one Purpose's
rooms.

**Merging.** For each entry (a recipe, `every`, a Group, a Dressing, a Weights
entry):

- an entry the base and earlier layers don't have is **added**;
- an entry that is already there is **refused, naming both files**, unless it
  says `mode`:
  - `mode = "add"`: its lines (or a Group's members) join the existing ones,
    after them. On a Weights entry, its Categories join the entry's, and a
    Category the entry already names is refused;
  - `mode = "replace"`: it stands instead of the existing entry, whole;
- a `mode` on a new entry is allowed; the entry is simply added.

`once` kinds join the base's. Layers merge in order: a build takes its
Purpose's layers, then its race's (both from `themes.toml`), then the ones the
request names, each once, at the place it first appears. In a zone with several
Districts, each room and corridor takes its own District's layers, and a Site
takes the zone's. Each layer is checked on its own (failures name its file),
then the merged set is checked as a whole (failures name
`rooms.toml + bones.toml`), so a layer that is sound alone can still break the
set. A line a layer wrote keeps its file in reports: the sidecar's Props and
drops name `bones.toml types.barracks props[0]`.

**The theme map.** `themes.toml`:

```toml
tomb = { layers = ["tomb"] }

[races]
goblin = { layers = ["goblin_clutter"] }
```

The names on the left are Purposes (dungeon themes); under `[races]` they are
the dungeon races and the Site Inhabitants. Every layer named must be a file in
`layers/`. A Purpose or race that isn't listed takes no layer. The shipped map
gives `tomb` and `cave` their layers and lists no race.

## Worked example: the `tomb` layer

[`rules/decor/layers/tomb.toml`](../rules/decor/layers/tomb.toml) is the tomb
Purpose's decor. Step 15 moved it out of `rooms.toml` and mapped it as
`tomb = { layers = ["tomb"] }`:

```toml
[layer]
name        = "tomb"
description = "Befallen's look: bones and debris, hanging chains, almost no light"

[weights.layer]
light = 0.1
furniture = 0.4
debris = 2.5
hanging = 2
```

**What moved, and why only this.** A layer the theme map gives to tombs reaches
tomb builds alone, so only what tomb rooms *alone* reach may move into it. A
tomb's rooms take entry_hall, passage, ossuary, ritual_chamber,
collapsed_gallery and vault
([`rules/rooms/purposes.toml`](../rules/rooms/purposes.toml)). Running
`coverage` over every Purpose's room types shows that another Purpose reaches
each of those recipes as well:

| Recipe | Purposes whose rooms reach it |
|---|---|
| `types.ossuary` | tomb, temple, corrupted_sanctum, sunken_ruin, ice_keep |
| `types.ritual_chamber` | tomb, temple, sunken_ruin |
| `types.vault` | tomb, mine_delve, lava_forge |
| `types.collapsed_gallery` | tomb, warren, mine_delve, lava_forge, ice_keep, cave |
| `types.entry_hall`, `types.passage` | most Purposes |

Moving the ossuary recipe would strip a temple's ossuary of its bones. So the
recipes stay in the base, and the layer holds the tomb's Weights as its own
`[weights.layer]`. A tomb room's light falls to 0.32 of a plain room's, and its
debris rises to 1.58. Because these Weights belong to the layer, any build that
takes the layer gets them: Decor rules "tomb" on a temple darkens it the same
way. (In step 15 they first moved as `[weights.themes.tomb]`, which only
tomb rooms read, so the layer did nothing on any other build.)

**How we proved nothing changed.** Base plus tomb loads the same `DecorRules` as
the base with the tomb's table pasted back in as the Purpose's entry
([`tests/test_decor_layers.py`](../tests/test_decor_layers.py)), so a tomb room
gets the same recipes and Weights as before. A decorated tomb build also gives
the same `.eqg` bytes as before the move (the `TOMB` golden in
[`tests/test_decor_builds.py`](../tests/test_decor_builds.py), captured first).
The sidecar's `decor` block now also lists `layers: ["tomb"]`.

**Taking it further.** To give a tomb's ossuaries something a temple's lack,
extend the base recipe from the layer instead of moving it:

```toml
[types.ossuary]
mode  = "add"
props = [ { kind = ["corpse", "skull"], at = "scatter", count = [1, 2], chance = 0.5 } ]
```

That changes tomb builds' bytes on purpose, so recapture the `TOMB` golden.

## Trying a layer on a build

You can try a layer on a build even when the theme map doesn't give it one. It
goes on top of the Purpose's layers:

- **Command line**: `python main.py ... --decor-layer bones` (repeat it for
  more layers, merged in order). An unknown name exits with code 2 and lists the
  known ones.
- **The page**: the Decor rules control (step 15 task 5) lists every file in
  `layers/` with its description (`/api/controls`' `decor_layers`).
- **The API**: `controls.decor_layers: ["bones"]` in a generate request; an
  unknown name is a 400.

Only Decor reads the layers. The geometry, rooms and Sites are the same with or
without them, and the sidecar's `decor.layers` names what a build took. The
builder caches one merged set per tuple of layers, per process, so restart the
server after you edit a layer file.

## The loop: check, draw

```bash
python scripts/topology_rules.py check rules/decor            # the base, each layer, each mapped theme
python scripts/topology_rules.py check rules/decor --strict   # ... failing on unmet Tags too
python scripts/topology_rules.py draw-decor                   # output/rules/decor.html
python scripts/topology_rules.py draw-decor --layer tomb      # ... with layers merged (repeatable)
```

1. **check** loads the base, then each file in `layers/` merged onto it alone,
   then each Purpose and race in `themes.toml` with its layers. It prints `ok`
   or `FAIL` for each step (a layer's line lists its entries). It lists the
   lines that no pack's model meets as `unmet`; these fail the check
   only with `--strict`, and at build time they drop. It exits with code 1 if
   anything failed:

   ```
   ok    decor/: decor, 24 type, 7 kind and 6 Site recipes, 7 groups, ...
   ok    decor/layers/cave.toml: decor layer, 14 entries: types.cave_mouth, types.cavern, ...
   ok    decor/layers/tomb.toml: decor layer, 1 entry: weights.layer
   ok    decor/themes.toml: decor theme map, 2 theme(s), 0 race(s)
   ok    theme cave (rooms.toml + cave.toml): merged
   ok    theme tomb (rooms.toml + tomb.toml): merged
   ```

2. **draw-decor** writes `decor.html` (use `--out` to put it elsewhere). The
   page shows Props per room and Category shares by zone type, race and Purpose
   (a mapped Purpose is drawn with its layers, as "theme tomb (+ tomb)"), by
   recipe, a schematic plan of each recipe, the Dressing, the Sets, and the
   unmet lines. `--layer` merges layers onto the whole page. Open it in a
   browser; `output/` is gitignored.

### What a check error looks like

Every failure names the file, the entry and the field:

```
crypt.toml › types.ossuary › mode: found nothing, expected mode = "add" (its props join the
    existing ones) or "replace" (they stand instead): types.ossuary is already in rooms.toml
crypt.toml › weights.themes.temple › light: found 0.5, expected a Category not already in
    weights.themes.temple (rooms.toml has it); mode = "replace" stands for the whole entry
nope.toml › layer › name: found "nope", expected a decor layer in decor/layers/: one of cave, tomb
```

## Traps

- **A recipe other Purposes reach is not one Purpose's to move.** Room types
  are shared between Purposes (an ossuary is in five). Check with `coverage`
  across every Purpose before you move a recipe into a Purpose's layer, and
  extend it with `mode = "add"` instead.
- **Write Weights squared.** The blend is a geometric mean with the default's
  1, so `debris = 2` gives 1.41, not 2. Use `override = true` only when the
  entry must stand alone (a city's), because it also silences the race and the
  Purpose.
- **`mode = "replace"` replaces the whole entry.** A Weights entry replaced
  with `light = 0.3` loses its other Categories, and a replaced recipe loses
  every line.
- **`mode = "add"` on Weights refuses a Category that is already there.** To
  change one, use `"replace"` and write the whole entry.
- **The merged set is checked as a whole.** A layer can be fine alone and
  still break the set: replacing `weights.default` without every Category fails
  as `rooms.toml + <layer>.toml`.
- **Unmet lines drop without a warning at build time.** A kind with no pack's
  model at the line's Mount places nothing. `check` lists these
  lines, and `--strict` fails on them.
- **The build caches the rules per process.** After you edit a layer, restart
  the server. (The room view, step 15 task 4, reads the files fresh.)
- **Scripts that load the base alone don't see a Purpose's layers.**
  `load_decor()` with no `layers` is the base. Anything that decorates a tomb
  room should load `layers_for(theme, race)` the way the builder does.

## Writing a layer (checklist for a person or a model)

1. Name the file for what it is (`layers/<name>.toml`), and give `[layer]` its
   `name` (the file's name) and a one-line `description` (the page shows it).
2. Decide who takes it: a Purpose or race in `themes.toml`, or only builds that
   name it.
3. For each entry, check whether the base already has it. If it's new, just
   write it. If it's there, use `mode = "add"` to extend it or `"replace"` to
   stand instead of it. A look over the whole build (lighter, darker, more
   debris) goes in `[weights.layer]`. A `weights.themes.<theme>` entry reaches
   only that Purpose's rooms, so on any other build it does nothing.
4. Use kinds that a pack has a model of at the line's Mount
   (`python scripts/check_pack.py --recipes` lists the lines none meets).
5. Run `check rules/decor`, then `draw-decor --layer <name>`, and compare the
   Props per room and the shares with the base page.
6. Try it on a build (`--decor-layer <name>`) and look at the rooms in the
   viewer. If a mapped layer changes shipped builds, recapture their goldens.
