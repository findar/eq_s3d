# The theme brief, format 1

What the theme brief holds, file by file and field by field, for a tool outside this repository
that reads it and makes an asset pack for a theme. It is written for that tool's author; nothing
here needs this repository's code to read.

A **theme** is a Purpose: what a dungeon is for (`tomb`, `fortress`, `cave` and 9 more), stored
in the field `dungeon_theme` ([glossary](ARCHITECTURE.md#glossary)). This page says "theme"
because the command and the folder do.

Made by [step 469](pillars/P-9-engineering/slices/S-469-theme-brief/tasks.md), phase 4d step 1 of
the [re-architecture](REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief). Its design is in
the slice's [`design.md`](pillars/P-9-engineering/slices/S-469-theme-brief/design.md).

## The command and the folder

```
python scripts/texture_brief.py --theme tomb
```

[`scripts/texture_brief.py`](../scripts/texture_brief.py) makes `--seeds` plans (8 by default) of
`--rooms` rooms (16 by default) for the zone type, rule set, theme and race it is given, and
gathers from them what art those builds would draw. It writes one folder,
`output/texture_brief/<label>/`, where the label joins the flags given with `_`
(`dungeon_classic_eq_tomb`), or `--output <folder>`.

**What `--seeds` changes.** More plans hold more room types, so more seeds can add Props, room
types, tags and the materials of a room no smaller sample drew. They no longer change which of
a role's looks or which doorway frame `slots.json` names: those are named whether a plan drew
them or not ([below](#what-the-brief-doesnt-promise)). More seeds do turn an entry's `drawn`
from `false` to `true`.

| File | Holds | Written by | New in format 1 |
|---|---|---|---|
| `brief.md` | the texture brief for a person: every rule and every material, with its template | [`generators/textures/brief.py`](../generators/textures/brief.py) | no |
| `slots.json` | every texture the plans draw or could have drawn in the rooms they hold, one entry a material ([below](#slotsjson)) | the same | no |
| `pack.toml` | a pack manifest to fill in for the finished pictures ([below](#packtoml)) | the same | no |
| `templates/<material>.png` | one template picture a material: today's picture under guide lines, for a person | the same | no |
| `layouts/<material>.png` | the same picture alone: the tile as the generator draws it today, `tile_px` square, 24-bit colour, with no guide lines, labels or border. It is the layout a tool repaints: the stones, boards or plates are where the mesh expects them | the same | no |
| `structure/<material>.npz` | for a texture laid in pieces, its structure as numbers ([below](#structure-file)): which piece each pixel belongs to and how far it is from the piece's edge. Geometry only | [`generators/textures/structure.py`](../generators/textures/structure.py) | no |
| `check_textures.py` | a copy of [`scripts/check_textures.py`](../scripts/check_textures.py), which checks finished pictures against `slots.json` with only Python, NumPy and Pillow | the same | no |
| `brief.json` | the format number, the theme's colours, words and light, the room types, the art style ([below](#briefjson)) | [`generators/theme_brief.py`](../generators/theme_brief.py) | yes |
| `props.json` | every kind of Prop the theme's decor rules ask for, with the pack limits ([below](#propsjson)) | the same | yes |

A reader starts at `brief.json`: its `files` field names the other files.

`brief.json` and `props.json` are UTF-8, indented by one space, with `\n` line ends and a final
newline ([`slots.json`](#slotsjson) is older and differs). Keys keep the order
these tables give them (`art_style` keeps its file's order). A list that is a set of names
(`room_types`, `looks`, `mounts`, `asked_by`) is sorted; any other list keeps the order its row
gives (`props` by category, `decor_layers` in merge order, `sets` best first). Colours in 0 to
255 are whole numbers; light colours in 0 to 1 and other fractions are rounded to 4 places. No
date, commit or path on this machine is written, so the same command on the same machine writes
the same bytes.

## Units

| Unit | Means |
|---|---|
| `u` | an EverQuest unit, about a foot: a player stands 6 u tall, and 1 m is 3.28 u |
| `m` | metres, the unit a Prop's glTF file is drawn in |
| `px` | pixels of a picture |
| `rgb` 0 to 255 | a colour as 8-bit sRGB values, red, green, blue |
| `rgb` 0 to 1 | a light colour, each channel a fraction |
| `%` | a measure in percent |

## The format number

`brief.json`, `props.json` and `styles/art_style.json` each carry `format`, `1` today.

- It goes up by one when a field is removed or renamed, or when a field's meaning or unit
  changes.
- A new field doesn't raise it. A reader ignores fields it doesn't know.
- `slots.json` and `pack.toml` carry no number of their own: they change with the brief's
  `format`.

## What the brief doesn't promise

- **The Props are what the sampled plans ask for, not every build's.** A kind joins `props.json`
  only when one of the `--seeds` plans has a room (or corridor) whose decor rules ask for it. A
  room type the plans never drew is missing; more seeds find more.
- **The materials are those the sampled plans drew, and what those plans could have drawn.**
  `slots.json` names three things: every material a sampled plan drew; every look a role those
  plans' rooms asked for can pick (a tomb's ossuary asks for a bone wall, one of four picked
  for each District, and all four are named); and the theme's doorway frame, where a sampled
  plan holds a room that keeps a door. The last two are named whether a plan drew them or not,
  and `slots[].drawn` says which. Still missed:
  - **A role no sampled room asked for.** A room type the plans never drew asks for nothing;
    more seeds find more.
  - **The frame and carved tiles of a wall not drawn.** A build frames a finished wall's
    doorways in its own masonry and lays a carved band and panel on it. The brief makes those
    for the walls its plans drew, not for a look's wall that is only named. No look that is one
    of several choices takes any today.
  - **A frame's second picture.** A theme lists a second doorway picture, taken only where a
    wall at the door draws the first. The brief names the one a frame takes beside the walls
    its plans hold.
  - **A frame in a theme whose sampled plans hold no room that keeps a door.** None is named
    from the theme's list alone.
  - **The rough form of a look not picked.** A room with hewn or rough walls draws its wall's
    look as rough rock, under another name (`water_rock_wall` for `water_wall`). A look named
    and not drawn is named as the rules name it, before that. No role with more than one look
    is asked for by such a room today.
- **Tags the layout adds are missing.** The brief reads plans, not laid-out builds. A wing is
  made when the layout runs, so a wing's tags (`garrison`, or `crypt` from a wing) are on no
  room the brief sees, and a decor rule that tests one is never reached. The `looks` list has
  the same gap.
- **Props of wilderness Sites are not in it.** Their recipes are chosen by a build's placement,
  which the brief doesn't run.
- **A theme's flags are not in format 1.** What a theme does beyond its look (islands, lava, its
  liquids) is keyed by its name in the code today; a later step of phase 4d makes those flags,
  and a later format may carry them.
- **Colour roles the code doesn't read** (ceiling, trim, accent, metal, light) come when a
  theme's file lists them: `colours` then holds them, and `faded` stays the floor and the wall.
  No shipped file lists one today. A theme's vaulted ceiling is in `slots.json`, as a material.
- **The brief is not the build.** Nothing in a build reads the brief, `props.json` or
  `styles/art_style.json`.

## `brief.json`

| Field | Type | Meaning | Unit | From |
|---|---|---|---|---|
| `format` | integer | the format number ([above](#the-format-number)) | | a constant in `generators/theme_brief.py`, `FORMAT` |
| `title` | string | the folder's label with every `_` a space (`dungeon classic eq tomb`), as `brief.md`'s title | | the command's flags |
| `zone_type` | string | the zone type of the sampled plans (`dungeon`) | | `--zone-type` |
| `rule_set` | string | their rule set (`classic_eq`) | | `--rule-set` |
| `theme` | string | the theme; `""` where none was given | | `--theme` |
| `race` | string | the race; `""` where none was given | | `--race` |
| `seeds` | integer | how many plans were sampled | plans | `--seeds` |
| `rooms` | integer | each plan's room count | rooms | `--rooms` |
| `colours` | object | `{"floor": {"rgb": [r, g, b], "words": "..."}, "wall": {...}}`: each colour role the theme's file lists, its base colour and a few words, in the order floor, wall, ceiling, trim, accent, metal, light. Every shipped theme lists the floor and the wall today, and no other. `{}` for a theme whose file lists no colours (none of the 12 today), a theme no file has, or when no theme was given | `rgb` 0 to 255 | the theme's file, `rules/themes/<theme>.toml` `[colours.<role>]`, read by [`ai/themes.py`](../ai/themes.py) |
| `colours_hold` | string | where `colours` apply: `"every zone"`, or `"multi-District zones"` for a theme whose palette is a District's only (in a zone of one District it keeps the base materials). `""` where `colours` is `{}` | | the theme's file, `rules/themes/<theme>.toml` `colours_hold` (`"every zone"` where the file leaves it out), read by [`ai/themes.py`](../ai/themes.py) |
| `faded` | object | `{"abandoned": {"floor": ..., "wall": ...}, "ruined": {...}}`: the same two colours faded for an abandoned and a ruined District, each `{"rgb", "words"}`, the words starting `"<level>, faded: "` | `rgb` 0 to 255 | `semantics._desaturate(rgb, level)` at `semantics.VARIANTS` levels 1 and 2 |
| `light` | object | `{"as built": [r, g, b], "abandoned": [...], "ruined": [...]}`: the theme's light colour at each wear level. Holds in multi-District zones only | `rgb` 0 to 1, 4 places | `semantics.purpose_light(theme, level)`, levels 0 to 2, from [`rules/lights/districts.toml`](../rules/lights/districts.toml) |
| `room_types` | list of strings | the room types the sampled plans' rooms take, sorted (`ossuary`, `vault`) | | each plan's `room.semantic_type` |
| `art_style` | object | the whole of `styles/art_style.json` ([below](#stylesart_stylejson)) | | that file |
| `texture_style` | object | the texture style guide: light, finish, wear and the four look measures, with what is still open | | [`styles/texture_sheet.json`](../styles/texture_sheet.json) `style`, whole |
| `files` | object | the other files: `{"textures": "slots.json", "props": "props.json", "pack": "pack.toml", "templates": "templates/", "check": "check_textures.py", "readme": "brief.md", "layouts": "layouts/", "structure": "structure/"}` | | constants |

## `props.json`

| Field | Type | Meaning | Unit | From |
|---|---|---|---|---|
| `format` | integer | the format number | | `FORMAT` |
| `zone_type`, `theme`, `race`, `seeds`, `rooms` | as in `brief.json` | the plans the Props were gathered from | | the command's flags |
| `decor_layers` | list of strings | the decor layers the theme and race take, in merge order (`["tomb"]`); `[]` for none | | `generators.decor.rules.layers_for(theme, race)`, the files under [`rules/decor/layers/`](../rules/decor/layers/README.md) |
| `sets` | list of strings | the Sets a room of this theme takes, best first (`["neutral"]`; a goblin zone `["goblin", "neutral"]`): a model's `set` should be one of them | | `load_decor(...).sets.sets_for(zone_type, race, theme)`, from [`rules/decor/sets.toml`](../rules/decor/sets.toml) |
| `looks` | list of strings | the room tags the sampled rooms carry, sorted (`bone`, `ruined`): what a model's `looks` can name to be preferred in this theme's rooms | | `generators.tags.room_tags(spec, room, {}, race)`, with the room's race (`room_race`) as placement passes it; tags are defined in [`rules/tags/tags.toml`](../rules/tags/tags.toml) |
| `limits` | object | what the pack check holds every model to, as written in [`rules/packs.toml`](../rules/packs.toml) `[limits]` | | `packs.rules.load_rules().limits` |
| `limits.triangles` | integer | a model over this is warned of | triangles | the same |
| `limits.triangles_most` | integer | a model over this is refused | triangles | the same |
| `limits.texture` | integer | a picture's longest side, at most | px | the same |
| `limits.file_mb` | number | any one file of a pack, at most | MB | the same |
| `limits.longest` | number | a Prop's longest side, at most | u | the same |
| `limits.shortest` | number | a Prop's longest side, at least | u | the same |
| `units` | object | `{"u_per_m": 3.28, "player_u": 6}`: 1 m is 3.28 u, and a player stands 6 u tall | u | `styles/art_style.json` `scale` |
| `props` | list | one entry a kind, ordered by category as [`rules/packs.toml`](../rules/packs.toml) lists them (light, container, furniture, hanging, structure, debris, plant, other), then by kind | | [below](#each-entry-of-props) |

### Each entry of `props`

| Field | Type | Meaning | Unit | From |
|---|---|---|---|---|
| `kind` | string | the kind (`urn`): what a model's `kind` in `pack.toml` names | | the recipe line |
| `category` | string | its category (`container`) | | `load_rules().kinds[kind].category` |
| `mounts` | list of strings | where the theme's rules stand it, sorted: `floor`, `wall`, `ceiling` or `raised` (on a table) | | `generators.decor.rules.mount_of(line.at)` for each line that asks for it |
| `mount_default` | string | the mount a model of this kind has unless its manifest says | | `load_rules().kinds[kind]` |
| `solid` | boolean | `true`: a player can't walk through a model of this kind unless its manifest says `solid = false` | | the same |
| `first_choice` | boolean | `true` when some line names it first; `false` when it is only ever an alternative (in `kind = ["urn", "vase"]`, the vase) | | the line's order of kinds |
| `rooms` | integer | how many of the sampled rooms and corridors ask for it (a plan's corridors count as one): a rough share of how often a build wants one | rooms | counted over the plans ([below](#where-the-props-come-from)) |
| `asked_by` | list of strings | every recipe entry that asks for it, named as the decor check names one (`"rooms.toml types.ossuary"`, `"rooms.toml every"`, `"rooms.toml dressing.treasure"`; a layer's entry by its file's name, `"cave.toml types.grotto"`; a Group member as `groups.<name>`), sorted | | the line's `where` (file and entry) |
| `stock` | object or null | the kind's row of `styles/art_style.json` `kinds` (stock sizes, triangles, texture size); `null` for a kind stock places fewer than 5 of | | `styles/art_style.json` |

### Where the Props come from

For each sampled plan, and each room in it, the brief asks the decor rules what placement would
ask them, with the room's facts from the plan. The rules are explained in
[`docs/DECOR_RULES.md`](DECOR_RULES.md); in short:

1. A room's theme is its own, or else the zone's. Its rules are the base
   [`rules/decor/rooms.toml`](../rules/decor/rooms.toml) with the theme's and race's layers on
   top.
2. The room's lines: the recipe for its room type and kind, the `[[when]]` recipes whose
   conditions hold for the room, the `every` lines, and the Dressing of each point of interest
   in it (an altar, a boss, a treasure).
3. A plan with corridors adds its zone type's corridor recipe once (a dungeon's: wall lights,
   benches, barrels, chains, webs and rubble).
4. A line counts when its chance is above 0 and the room's Weights at the default controls
   don't turn its category off. Dressing lines and a typed room's defining Set skip the Weights,
   as placement draws them. A Group counts each member, at the member's own mount.

The tags in step 2 are the plan's, with no layout: see
[what the brief doesn't promise](#what-the-brief-doesnt-promise).

## `slots.json`

Written by the texture brief before format 1, and unchanged by it but for `slots[].drawn`: UTF-8, indented by one space,
with no final newline and the line ends of the machine that wrote it (`\r\n` on Windows; parse
it, don't compare its bytes). The texture sheet,
[`styles/texture_sheet.json`](../styles/texture_sheet.json), says what each slot is.

| Field | Type | Meaning | Unit |
|---|---|---|---|
| `title` | string | the brief's title, as `brief.json`'s | |
| `tile_px` | integer | every picture's side | px |
| `look_bands` | object | by look profile, the band of the four look measures a picture keeps to (from `styles/<profile>.json` `textures.look`) | |
| `slots` | list | one entry a material, by slot then name | |
| `fidelity_bands` | object | by look profile, how rich the stock game's pictures are: [the stock fidelity](#the-stock-fidelity). Advice; the check does not judge it | |
| `slots[].file` | string | the picture's file name: the game's material name and `.png`. A liquid is named by the liquid it is drawn as (`liquid_holy_water.png`, `liquid_blood.png`), and a water column's falling water by that name and `_fall`; its `texel_density` is `null`, as the pack that paints it says its size | |
| `slots[].kind`, `slot` | string | the texture sheet's slot: its key and its name | |
| `slots[].repeats` | string | how the tile repeats on the mesh: `both`, `across`, `strips` (a frame's strips) or `none` | |
| `slots[].layout` | string | how the picture is laid out (`tile`, `frame_strips`, `frieze`, `panel`, `trim_band`, `none` for a face never seen) | |
| `slots[].size_px` | integer | the picture's side | px |
| `slots[].family` | string or null | the painted recipe's family (`dressed_stone`); `null` for none | |
| `slots[].average_color` | list or null | today's picture's mean colour: keep within `color_tolerance` of it | `rgb` 0 to 255 |
| `slots[].base_color` | list | the material's base colour | `rgb` 0 to 255 |
| `slots[].texel_density` | number or null | the world size one tile covers on its surface | u |
| `slots[].matches` | string or null | the wall a frame, band or panel must match | |
| `slots[].pattern`, `motif`, `look` | string or null | the stones and pattern, the carving's motif, and which look band it keeps to, in words | |
| `slots[].look_profile` | string or null | the look band's profile, a key of `look_bands` | |
| `slots[].own_targets` | object or null | the measures this material keeps of its own, with today's value as its target | fraction |
| `slots[].own_tolerance` | number | how far from an own target a picture may be | fraction |
| `slots[].color_tolerance` | integer | how far from `average_color` a channel may be | `rgb` 0 to 255 |
| `slots[].guides` | list | what the template draws: `["hline", y]`, `["vline", x]`, `["box", [x0, y0, x1, y1, label]]`, `["note", text]` | px |
| `slots[].layout_file` | string or null | the material's plain picture, from the brief's folder (`"layouts/tomb_wall.png"`); `null` where it has no painted recipe (a liquid, a face never seen) | |
| `slots[].words` | string or null | what the texture shows, in the build's own words (`"frieze carved in sealed tomb stone, carved niches"`). A theme's floor and wall carry the words of `brief.json`'s `colours`; a doorway frame, band or panel names its wall's. Some are only the material's name spelled out (`"trim sill wall"`): a tool should add its own where they are thin | |
| `slots[].structure_file` | string or null | the texture's structure, from the brief's folder (`"structure/tomb_wall.npz"`); `null` where it has no pieces or none is given yet | |
| `slots[].drawn` | boolean | `true`: one of the sampled plans drew the material. `false`: none did, and it is named because a build of the theme can draw it: a look a role a sampled room asked for can pick, or the theme's doorway frame. An entry not drawn has every other field, its layout picture, its template and its structure file, made the same way; a tool that wants every look paints them all, and one that wants only what the sample showed keeps those that are `true` | |

A tool that paints a texture starts from `layout_file` and keeps what it shows in place; the
template is the same picture marked up for a person to read. The words are those the build's
materials carry (`MaterialSpec.description`); the brief writes none of its own. A themed liquid's words and base colour are its painter's, set by `liquid_words` in `generators/textures/brief.py`, not the build's.

`check_textures.py`'s opening lines say how the four look measures are taken.

### The stock fidelity

<a id="the-stock-fidelity"></a>
`fidelity_bands` tells an art tool how rich a picture of the stock game is, so its own need
not be richer or poorer. It is by look profile, like `look_bands`, and measured on the same
stock pictures (256 px a side). Each measure gives its 10th, 50th and 90th percentile
(`p10`, `p50`, `p90`).

| Measure | Meaning | Unit |
|---|---|---|
| `colours` | how many different colours the picture has, as the game draws it. A compressed stock picture shows more colours than its artist chose | count |
| `detail_px` | the size of the picture's finest detail: the smallest of 32, 64 and 128 the picture can be shrunk to (each pixel the average of those it covers) and scaled back up from (bicubic) with its brightness off by no more than a quarter of its own spread (root mean square, against the standard deviation of its brightness); 256 where none will do. A wave 64 pixels long measures 32, one 32 long 64, one 16 long 128 | px across the picture |

A tool measures its own picture the same way
([`analyzer/style_builder.py`](../analyzer/style_builder.py), `fidelity_stats`). A profile
measured before these numbers existed has no entry.

<a id="structure-file"></a>
## `structure/<material>.npz`

A texture's joints must be clear and straight, and an image model can't promise that. A tool
that draws the joints itself can, when it knows exactly where each piece is. This file says
so. It is a NumPy archive (`numpy.load`); every array but `joint` is `tile_px` square, row by
row from the top.

| Array | Type | Meaning | Unit |
|---|---|---|---|
| `piece` | int32 | the number of the stone, brick, slab or board the pixel belongs to. A piece cut by the tile's edge keeps its number on the other side | |
| `dx`, `dy` | float32 | the pixel's offset from its piece's left and top edge. Use these, not the pixel's place in the tile, to carry something across a piece: they don't jump where a piece wraps. A piece laid on a slant (a herringbone brick) gives them along its own length and width; an irregular stone gives them from the top left corner of the box round it | px |
| `piece_w`, `piece_h` | float32 | the size of the pixel's piece (a slanted piece's own length and width; the box round an irregular stone) | px |
| `edge` | float32 | the distance to the piece's nearest edge; 0 on the line between two pieces | px |
| `joint` | float32, one number | the joint's width as the placeholder draws it: a pixel with `edge` under half of it is in the joint | px |
| `carved` | uint8 | 1 where a carved band or panel takes the wall (`slots[].motif` names the carving), else 0 | |

A vault of mouldings (ribbed or coffered) adds five more, after those. Its pieces are what
lies under the mouldings: a ribbed vault's web courses (given under the ribs too), a coffered
vault's coffers (one piece each, `joint` 0).

| Array | Type | Meaning | Unit |
|---|---|---|---|
| `rib` | float32 | the distance from the middle line of the nearest rib (a ribbed vault) or from the coffer's border, which is the middle of the rail between two coffers (a coffered vault) | px |
| `boss` | float32 | the distance from the middle of the nearest boss or rosette | px |
| `rib_w` | float32, one number | a pixel with `rib` under this is on the rib or rail | px |
| `rib_foot` | float32, one number | where the rib's foot or the rail's steps end: beyond it is the web or the coffer's sunk field | px |
| `boss_r` | float32, one number | a pixel with `boss` under this is on the boss | px |

A wall of bones and a trim add three more, last. These two are their shapes and no more: a
skull's dome and sockets, a bone's knobs, a sill's shelf. Where a piece lies doesn't say what
it is, so for these families alone the file gives the placeholder's own height.

| Array | Type | Meaning | Unit |
|---|---|---|---|
| `relief` | float32 | the placeholder's own height: 0 at the ground, 1 at the highest point of the tile. A guide to the forms, not a demand | |
| `kind` | uint8 | what the pixel is: 0 the ground (the dark between bones, mortar, the wall under a trim), 1 a skull, 2 a bone, 3 stone or brick, 4 wood (a shelved bone wall's boards and upright; only a wall of bones has it) | |
| `hole` | uint8 | 1 where a bone is hollow (a skull's sockets and nose, a bone's marrow), else 0 | |

Their pieces: one to each bone or skull, as the placeholder stacks them, the nearer over the
farther. Piece 0 is the ground, and `joint` is 0: the ground is what lies between two bones. A
stone sill's pieces are its long slabs, each from the tile's top to the sill's foot, with a joint
between two slabs. A skull cornice is one course of stones with a rope and a row of skulls carved
in it: its pieces are the stones, and a skull's sockets and nose and the cuts of the rope are in
`hole`.

**Geometry only.** The file holds no bevel, lit edge, colour, nail or stain, and but for
`relief` no height. How a texture is shaded, which stones stand proud and what a carving looks
like are the art tool's to decide; this project keeps no setting for them. That holds for
`relief` too: how strongly a bone is lit, what it is made of and its colour are the art
tool's. The pictures this project paints itself are placeholders.

**Which textures have one.** Those whose painter lays pieces by a rule this file can repeat
exactly: dressed stone and brick, a doorway frame's strips, paving and polished slabs laid in
a bond, paving of irregular stones, cobbles and setts, a deck of boards, floor boards, a
barrel vault's bricks (a running bond, a herringbone, coursed blocks), a corbelled vault's
courses, a ribbed or coffered vault (its pieces and where its mouldings are), and a carved
band or panel on a wall of pieces (its wall's pieces, with `carved`), a wall of bones
(stacked, set in mortar, or on shelves), and two trims (a stone sill, a skull cornice).
Irregular stones and bones are the placeholder's own: they come from the same seed. A texture
with no pieces has none, and its `structure_file` is `null`: cave rock and ice (one surface),
every other trim (a moulding's profile), metal. A doorway sheet has none either: it is a pack
picture drawn as it is, with no recipe, so there is no layout to give. Two runs write the
same bytes.

## `pack.toml`

Written by the texture brief before format 1, and unchanged by it: a pack manifest for the
finished pictures. `[pack]` is left for the owner to fill in (`name`, `source`, `author`,
`licence`, `may_commit`), and `[textures]` has a line a material that draws a picture,
`<material> = { slot = "<slot>" }`, drawn by a sampled plan or not. The format of a pack, its `[models]` for Props and its
`[textures]`, is in [`packs/__init__.py`](../packs/__init__.py); `python scripts/check_pack.py
<folder>` checks one ([`scripts/check_pack.py`](../scripts/check_pack.py)). A Prop's model entry
names a `kind` from `props.json`.

<a id="the-ledger-of-an-accepted-pack"></a>
## The ledger of an accepted pack

A pack of accepted pictures (the first is [`packs/painted_all/`](../packs/painted_all/SOURCE.md))
carries a `ledger.json` beside its `pack.toml`: `pictures`, by picture file, each with the
picture's `fingerprint` and `sha256` and how it was made. This project makes both hashes again
to say whether a picture still answers what its theme asks
([`scripts/pack_ledger.py`](../scripts/pack_ledger.py), `python scripts/pack_ledger.py <pack folder>`),
so the recipe is a promise in both directions: the tool that writes the ledger and this check
must hash the same bytes.

Both are SHA-256, as lower-case hex, over a list of parts in order. Each part is preceded by
its length in bytes as an unsigned 8-byte number, little end first.

| Hash | Parts, in order |
|---|---|
| `sha256` | 1. the accepted picture's file, byte for byte |
| `fingerprint` | 1. the picture's entry of `slots.json`'s `slots`, parsed, without [the keys that describe only](#keys-that-describe-only), and written again as Python's `json.dumps(entry, sort_keys=True)` does: keys sorted, `", "` between items and `": "` after a key, anything outside ASCII as `\uXXXX`, numbers as Python writes them; in UTF-8 |
| | 2. `slots.json`'s `tile_px` as decimal text (`256`) |
| | 3. the file `layout_file` names, byte for byte; no bytes where it is `null` |
| | 4. the file `structure_file` names, byte for byte; no bytes where it is `null` |

What follows from it:

- The fingerprint covers every field of the entry but the keys that describe only, so **any
  other field added to, removed from or renamed in `slots.json`'s entries changes every
  picture's fingerprint**, whether or not anything about the picture changed, and every accepted
  picture then reads as stale until its pack is released again.
- A picture's entry is the same in every brief that names it: it depends on the material alone,
  not on the brief's title, its theme, or the other materials in it.
- The layout picture and the structure file are painted, so their bytes are those of this
  project's kind of machine ([`docs/LESSONS.md`](LESSONS.md), "A build's bytes depend on the
  processor and the system"). A fingerprint is made, and checked, on that kind of machine.
- A picture whose fingerprint no longer matches is stale. How it is cleared is in the pack's
  `SOURCE.md`: the pack is released again, or the picture is taken out of it; the check is never
  loosened.

<a id="keys-that-describe-only"></a>
**Keys that describe only.** Both sides take these keys out of the entry before hashing it, so
a picture's fingerprint is the same with and without them. A key is one of them only when it
says nothing of what the picture must be. A key joins the list only with a line here, and in
`DESCRIBES_ONLY` of [`scripts/pack_ledger.py`](../scripts/pack_ledger.py) in the same change.

| Key | Why it is left out |
|---|---|
| `drawn` | whether a sampled plan drew the material: it changes with the plans sampled, not with the picture asked for |

## `styles/art_style.json`

[`styles/art_style.json`](../styles/art_style.json) is the Prop art style as data: every number
and rule of [`docs/PROP_STYLE.md`](PROP_STYLE.md) and the by-kind table of
[`docs/PROP_BUDGETS.md`](PROP_BUDGETS.md). The brief copies it whole into `brief.json`
`art_style`. The guides are the prose for a person, with the reasons; this table says where each
field is, not what the numbers are.

| Field | Type | Meaning | Unit | From |
|---|---|---|---|---|
| `format` | integer | the format number | | |
| `about` | string | one line on what the file is | | |
| `sources` | object | where the numbers come from: the two guides (`style`, `budgets`), the stock catalogue's commit (`catalogue`), how many stock models and Props were counted (`catalogue_models`, `catalogue_archives`, `placed_props`, `placed_props_classic`), when and on how many textures the looks were measured (`textures_measured`, `textures_measured_count`, `textures_measured_models`), and the files the format, the pack rules, the measures and the painting rules live in (`pack_format`, `pack_rules`, `texture_measures`, `painting`) | counts of models and textures; a date | the guides' opening lines |
| `era` | object | `default` (`classic`), what it `covers` (the original game through Velious) and the `upper_edge` (Luclin, Planes of Power) | | PROP_STYLE, ["The look in one paragraph"](PROP_STYLE.md#the-look-in-one-paragraph) |
| `look` | list of strings | the look's rules, one short line each | | the same, and ["Textures"](PROP_STYLE.md#textures) |
| `triangles.match_eras` | list of strings | the stock eras whose counts to match (`classic`, `kunark`) | | PROP_STYLE, ["Shape and triangles"](PROP_STYLE.md#shape-and-triangles) |
| `triangles.classes` | list | each class of Prop: `class`, `examples` (kinds), `about` `[lo, hi]` (`null` for no bound), `at_most` (`null` for none), `note`; small clutter also has `crate` | triangles | the same |
| `triangles.round_sides` | list | the sides a round part has | sides | the same |
| `triangles.rules` | list of strings | where triangles go and where they don't | | the same |
| `triangles.pack_check` | object | the pack check's `warn_over` and `refuse_over`, and the file they are `from` | triangles | [`rules/packs.toml`](../rules/packs.toml) `[limits]` |
| `textures.measures` | object | by measure (`lum_mean` brightness, `lum_std` contrast, `saturation` colour strength, `edge_energy` fine detail), then era (`classic_to_velious`, `luclin_and_pop`): `{middle_half: [lo, hi], median}`; contrast's median is `null` | `%` | PROP_STYLE, ["Textures"](PROP_STYLE.md#textures) |
| `textures.measures_unit`, `measures_about`, `reading` | string | the measures' unit (`%`), where each measure is defined (the texture sheet's `style.measures`), and what the numbers say in words | | the same |
| `textures.size_px` | object | `default` 256, `large` 512, `small` `[64, 128]`, `max` 1,024, `power_of_two`; and how many stock textures are at 256, 512 and 1,024 (`stock_at_<n>`) of `stock_models` | px; counts | the same, and PROP_BUDGETS |
| `textures.per_prop` | object | `usual` `[1, 2]` textures a Prop, the stock `stock_median` and `stock_p90`, and `share` (share one sheet across a set) | textures | the same |
| `textures.alpha` | object | when a picture may have alpha: `use`, `cut_out_only`, `soft` | | PROP_STYLE, ["Textures"](PROP_STYLE.md#textures) |
| `wear.tiers` | list | the three wear tiers (`as built`, `abandoned`, `ruined`), each `{tier, what}` | | the same; `tiers_from` names the texture sheet's `style.wear` |
| `wear.conditions`, `wear.rules` | list of strings | the model conditions (`pristine`, `ruined`) and how a ruined model is made and used | | the same |
| `scale` | object | `player_m` 1.83 and `player_u` 6 (a player's height), `u_per_m` 3.28, `export_unit` `m`, the pack check's `longest_u` 100 and `shortest_u` 0.2 with the guide's `longest_m` 30 and `shortest_m` 0.06, `limits_from`, and the `rule` on size | m and u, as named | PROP_STYLE, ["Size and scale"](PROP_STYLE.md#size-and-scale) |
| `model` | object | the glTF rules: `format`, `files`, `one_per_file`, `triangles_only`, what is `not_inside`, `up` `+Y`, `front` `+Z`, `unit` `m`, the `origin` by mount, what the pack check measures (`measured_by_check`), the manifest `flags` (`solid`, `indoors`, `column`, `upside_down`, `front`) with what each means, and `rules` | | PROP_STYLE, ["Built so the generator can place it"](PROP_STYLE.md#built-so-the-generator-can-place-it) |
| `kinds` | object | by kind, every kind stock places at least 5 of (78 today) | | the two guides' tables ([below](#each-entry-of-kinds)) |

### Each entry of `kinds`

| Field | Type | Meaning | Unit | From |
|---|---|---|---|---|
| `models` | integer | how many stock models of the kind were measured | models | PROP_STYLE's size table |
| `height_m`, `width_m`, `depth_m` | number | a stock model's usual size | m | the same |
| `mount` | string | where stock stands it: `floor`, `wall`, `ceiling` or `raised` | | the same |
| `solid` | string | `solid`, `partial` or `passable`: how much of it stops a player | | the same |
| `triangles` | object | `median`, `p90`, `max`, `classic_median`, `classic_max`; `null` where the guide shows none | triangles | PROP_BUDGETS, ["By kind"](PROP_BUDGETS.md#by-kind) |
| `texture_px` | integer | the usual picture side | px | the same |

A change to the style goes in `styles/art_style.json` first, then in the guides.

## The fixture

[`tests/fixtures/brief/tomb/`](../tests/fixtures/brief/tomb/brief.json) holds the tomb brief's four data files, `brief.json`,
`props.json`, `slots.json` and `pack.toml`, from `python scripts/texture_brief.py --theme tomb`
(8 seeds, 16 rooms). Not `brief.md`, whose wording may change freely, nor the templates, the
layouts, the structure files or the check script. [`tests/test_theme_brief.py`](../tests/test_theme_brief.py) (a `slow` test, so in the full tier only)
writes a fresh tomb brief and compares the four files with the fixture, naming the first field
that differs.

**Refreshing it** is only for a change that means to change a theme's look data (a palette, a
texture recipe, a decor recipe a tomb room takes), never to make the test pass:

1. Write the brief to a scratch folder:
   `python scripts/texture_brief.py --theme tomb --output <scratch folder>`.
2. Copy its `brief.json`, `props.json`, `slots.json` and `pack.toml` over
   `tests/fixtures/brief/tomb/`.
3. Say in the commit what changed in the files and why.

The bytes are measured on this project's kind of machine, as every recorded hash here is
([`docs/LESSONS.md`](LESSONS.md), "A build's bytes depend on the processor and the system"):
`slots.json` holds numbers measured on painted pictures. Refresh the fixture on the same kind of
machine.
