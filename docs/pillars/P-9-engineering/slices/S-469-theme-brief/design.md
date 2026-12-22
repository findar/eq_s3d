# Design — S-469 The theme brief, format 1

How [phase 4d's step 1](../../../../REARCHITECTURE.md#phase-4d-themes-as-data-and-the-brief) fits today's code. Read with [`requirements.md`](requirements.md).

## Where the plan and the code differ

Read from master `f29dd189` (2026-12-22, the commit that recorded D-9). The cards are written to the code.

| The plan says | The code today | So the cards |
|---|---|---|
| `props.json` holds, for each kind, "the size and triangle limits from `rules/packs.toml`" | [`rules/packs.toml`](../../../../../rules/packs.toml) `[limits]` has one set for every kind (warn over 1,500 triangles, refuse over 20,000, a side of 0.2 to 100 u, a picture side of at most 1,024 px, 16 MB a file). Numbers by kind are in the two guides: stock sizes in [`docs/PROP_STYLE.md`](../../../../PROP_STYLE.md), stock triangle counts in [`docs/PROP_BUDGETS.md`](../../../../PROP_BUDGETS.md) | `props.json` carries `[limits]` once, at its top; each kind carries its stock row from `styles/art_style.json` (`stock`), or `null` for a kind stock places fewer than five of |
| "The art style moves from prose to a data file" | `PROP_STYLE.md` is also the guide a person or a modelling agent is handed, with a prompt block to paste | `styles/art_style.json` holds every number and rule of the two guides and is the one the brief reads. `PROP_STYLE.md` keeps its prose, tables and prompt block for people, and opens by naming the JSON as the data form: a change goes in the JSON first, then the guide. No test ties the two; task 1 and the step's check compare them once, number by number |
| "The theme's colours and words as the code has them" | Four tables in [`generators/semantics.py`](../../../../../generators/semantics.py): `_THEME_PALETTES` (8 themes, every zone), `_DISTRICT_PALETTES` (4 themes, multi-District zones only), `PURPOSE_PALETTES` (the two merged: all 12), and `_TINT_PALETTES`, keyed by the elemental tint (lava, ice, water), not by theme. Each gives a floor and a wall: a colour and a few words. Abandoned and ruined Districts fade them (`_desaturate`). Each Purpose's light is in [`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml), read by `PURPOSE_LIGHTS` and `purpose_light` | `brief.json` takes the floor and wall from `PURPOSE_PALETTES`, says whether they hold in every zone or only in multi-District ones, adds the two faded levels and the light at each level. The tint tables are left out: a tint is a control of its own, not a theme |
| "Each kind of prop the theme's decor rules ask for" | Decor rules ask by room type, room kind, tags and POI purpose ([`rules/decor/rooms.toml`](../../../../../rules/decor/rooms.toml)), not by theme. Only two themes have a decor layer of their own ([`rules/decor/themes.toml`](../../../../../rules/decor/themes.toml): tomb, cave). Which room types a theme's rooms take is decided while a plan is made | gather from the plans the brief already samples (`--seeds`, the texture brief's own way), each room through the decor rules' own lookups ([`props.json`](#where-props-come-from)) |
| "One brief is committed as a fixture"; step 8: "the fixture from step 1 must come out the same; that is the proof, with no new test" | Phase 4d steps 3 to 7 move the very values the brief gathers (palettes, recipe rows) | one slow test compares a fresh tomb brief with the fixture ([the fixture](#the-fixture)), so each of those steps finds a changed value at its own close, not at step 8. Step 8 then needs no new test |
| "One command writes one folder for a theme" | `scripts/texture_brief.py` takes `--zone-type`, `--rule-set`, `--theme`, `--race`, `--rooms`, `--seeds`, `--output`, and writes `output/texture_brief/<label>/` | the same command and folder; no new flag |
| `scripts/texture_brief.py` and the files it reads must not be held by phase 5 | It imports `ai.expand`, `ai.schema`, `generators.builder` (`assign_texel_densities`), `generators.textures.factory` and `generators.textures.brief`. The new gathering needs `generators.semantics`, `generators.decor.rules`, `generators.conditions`, `generators.tags` and `packs.rules`, read only. `plan_to_spec` imports `geometry` on its way, as it does today | no helper is needed in a held file; nothing held is edited |

## The folder

`python scripts/texture_brief.py --theme tomb` writes `output/texture_brief/dungeon_classic_eq_tomb/`, as today, now with two more files:

| File | Written by | New |
|---|---|---|
| `brief.md` | [`generators/textures/brief.py`](../../../../../generators/textures/brief.py) `write_brief` | no |
| `slots.json` | the same | no |
| `pack.toml` | the same | no |
| `templates/<material>.png` | the same | no |
| `check_textures.py` | the same (a copy of [`scripts/check_textures.py`](../../../../../scripts/check_textures.py)) | no |
| `brief.json` | `generators/theme_brief.py` (new) | yes |
| `props.json` | the same | yes |

`generators/textures/brief.py` doesn't change: the existing tests of it ([`tests/test_texture_sheet.py`](../../../../../tests/test_texture_sheet.py)) keep passing as they are. The script makes the plans once, under `texture_mode("procedural")` as today, and hands the same specs to both writers.

`generators/theme_brief.py` is in the `app` part of [`scripts/parts.toml`](../../../../../scripts/parts.toml), next to `generators.textures.brief` ("writes a theme's brief to a folder; the build never calls it"). It may import `generators`, `packs` and `scene`, so it adds no line to the known list. Every JSON file is written with sorted keys where the order carries no meaning, `indent=1`, UTF-8 and a final newline, and every float rounded (colours 4 places), so two runs give the same bytes.

## `brief.json`

| Field | Holds | From |
|---|---|---|
| `format` | `1` | a constant in `theme_brief.py`, `FORMAT` |
| `title` | the folder's label with spaces (`dungeon classic_eq tomb`) | the script, as `brief.md`'s title |
| `zone_type`, `rule_set`, `theme`, `race` | the plan the brief was made from; `""` where not given | the script's flags |
| `seeds`, `rooms` | how many plans were sampled, and their room count | the script's flags |
| `colours` | `{"floor": {"rgb": [r, g, b], "words": "..."}, "wall": {...}}`, 0 to 255; `{}` for a theme with no palette (none of the 12 today) | `semantics.PURPOSE_PALETTES[theme]` |
| `colours_hold` | `"every zone"` for a theme in `semantics._THEME_PALETTES`, else `"multi-District zones"` | as it says. A one-District war city, warren, corrupted sanctum or mine keeps the base materials |
| `faded` | `{"abandoned": {"floor": ..., "wall": ...}, "ruined": {...}}`: each colour through `semantics._desaturate(rgb, level)` and its words prefixed `"<level>, faded: "`, as `_apply_district_materials` registers them | `semantics.VARIANTS` levels 1 and 2 |
| `light` | `{"as built": [r, g, b], "abandoned": [...], "ruined": [...]}`, 0 to 1, rounded to 4 places; holds in multi-District zones only | `semantics.purpose_light(theme, level)`, levels 0 to 2 (from `rules/lights/districts.toml`) |
| `room_types` | the room types the sampled plans' rooms take, sorted | each spec's `room.semantic_type` |
| `art_style` | the whole of `styles/art_style.json` | that file |
| `texture_style` | the texture sheet's style guide | [`styles/texture_sheet.json`](../../../../../styles/texture_sheet.json) `style`, whole |
| `files` | `{"textures": "slots.json", "props": "props.json", "pack": "pack.toml", "templates": "templates/", "check": "check_textures.py", "readme": "brief.md"}` | constants |

No date, commit or path is written: they would make two runs differ. `_THEME_PALETTES` and `_desaturate` are private; they are read, not imported into anything that stays (phase 4d step 3 replaces both with the theme file, and step 8 points the brief there).

## `props.json`

| Field | Holds | From |
|---|---|---|
| `format` | `1` | `FORMAT` |
| `zone_type`, `theme`, `race`, `seeds`, `rooms` | as in `brief.json` | the script |
| `decor_layers` | the decor layers the theme and race take, in merge order (`["tomb"]`) | `generators.decor.rules.layers_for(theme, race)` |
| `sets` | the Sets a room of this theme takes, best first (`["neutral"]`; a goblin zone `["goblin", "neutral"]`) | `load_decor(...).sets.sets_for(zone_type, race, theme)` |
| `looks` | the room tags the sampled rooms carry, sorted: what a model's `looks` can name to be preferred here | `generators.tags.room_tags(spec, room, {}, "")` |
| `limits` | `rules/packs.toml` `[limits]` as written: `triangles`, `triangles_most`, `texture` (px), `file_mb`, `longest` and `shortest` (u) | `packs.rules.load_rules().limits` |
| `units` | `{"u_per_m": 3.28, "player_u": 6}`: a unit is a foot, a player 6 u tall | `styles/art_style.json` `scale` |
| `props` | one entry per kind, ordered by category as `rules/packs.toml` lists them, then by kind | below |

Each entry of `props`:

| Field | Holds | From |
|---|---|---|
| `kind` | the kind (`urn`) | the recipe line |
| `category` | its category (`container`) | `load_rules().kinds[kind].category` |
| `mounts` | the mounts the theme's lines ask it at, sorted (`["floor", "wall"]`) | `generators.decor.rules.mount_of(line.at)` |
| `mount_default`, `solid` | what a model of the kind is unless its manifest says | `load_rules().kinds[kind]` |
| `first_choice` | `true` when some line names it first; `false` when it is only ever an alternative (`kind = ["urn", "vase"]`: the vase) | the line's `kinds` order |
| `rooms` | how many of the sampled rooms (and corridors) ask for it: a rough share of how often a build wants one | counted below |
| `asked_by` | every recipe entry that asks for it, as the decor check names one (`"rooms.toml types.ossuary"`, `"rooms.toml every"`, `"rooms.toml dressing.treasure"`, `"layers/tomb.toml ..."`), sorted | `Line.where` (file and entry); a Group member is named `groups.<name>` |
| `stock` | the kind's row of `art_style.json` `kinds`, or `null` | `styles/art_style.json` |

### Where Props come from

For each spec the script made, and each room in it, the gatherer asks the decor rules what placement would ask them, with the room's plan facts:

1. The rules: `load_decor(RULES_DECOR_DIR, layers=layers_for(room theme, race))`, one load per distinct layer list. A room's theme is `room.room_theme or spec.dungeon_theme`, as the room context sets it.
2. The room's lines: `rules.recipe_for(room.semantic_type, room.kind, "room", spec.zone_type, facts)`, where `facts` is `generators.conditions.room_facts(theme, race, zone_type, kind, room_type, tags)` with the tags of step 4 below. So a `[[when]]` recipe joins where its conditions hold, as in `placement`. Then `rules.dressing_for(poi.purpose)` for each of the room's POIs.
3. Each spec with corridors adds `rules.recipe_for(source="corridor", zone_type=spec.zone_type)` once (a dungeon's is `corridors.dungeon`: wall lights, benches, barrels, chains, webs and rubble). The tomb trial below left corridors out; with them the list gains the corridor's kinds a tomb's rooms don't ask for (stool, fur_stack, barrel, crate, sack).
4. Tags: `generators.tags.room_tags(spec, room, {}, "")`. With no layout record, a wing's tags are missing: the plan has no wings yet. A `[[when]]` that tests a wing tag (`garrison`, `crypt` from a wing) is then not reached. The brief says so in `BRIEF_FORMAT.md`; it lists what the plans show, not every build.
5. A line counts when its `chance` is above 0 and `rules.factor(line, weights)` is above 0, with `weights = rules.weights_for(zone_type, race, theme, kind, room_type)` at the default control and Scales. So a category a theme's weights turn off is not asked for. A Group line counts each member, at the member's own `at`.

Tried on the tomb at `f29dd189` (8 seeds, 16 rooms, about 13 s for the plans): 31 kinds, from six room types (entry hall, passage, ossuary, ritual chamber, collapsed gallery, vault), the `every` lines, `when` entry 12 and three Dressings (altar, boss, treasure); the looks are `bone` and `ruined`.

## `styles/art_style.json`

Every number and rule of [`docs/PROP_STYLE.md`](../../../../PROP_STYLE.md) and the by-kind table of [`docs/PROP_BUDGETS.md`](../../../../PROP_BUDGETS.md), as data. It is a Prop guide, not a texture slot: it adds no slot or layout number to the texture sheet, so the texture-sheet rule of [`AGENTS.md`](../../../../../AGENTS.md) ("Architecture conventions") is not touched. Nothing in a build reads it.

| Field | Holds | From PROP_STYLE (or BUDGETS) |
|---|---|---|
| `format` | `1` | |
| `about`, `sources` | one line on what it is; the two guides, the stock catalogue commit `caa17cca` and the date measured | the guides' opening lines |
| `era` | `{"default": "classic", "covers": "the original game through Velious", "upper_edge": ["Luclin", "Planes of Power"]}` | "The look in one paragraph" |
| `look` | the paragraph's rules as a list of short strings (low polygon, flat faces, painted light from the top left, no normal, height, specular or AO map, colour in broad areas, nothing finer than 2 px at 256 px) | "The look in one paragraph", "Textures" |
| `triangles` | `classes`: small clutter (examples, under about 100; a crate 12), furniture (50 to 250), showpiece (up to about 500, 1,000 at most); `round_sides` `[8, 12]`; `rules` (silhouette over detail, flat cards for thin things, no hidden or zero faces) | "Shape and triangles" |
| `textures` | `measures`: the classic-to-Velious and Luclin-and-PoP middle halves for brightness, contrast, colour strength and fine detail (percent, with medians), keyed as the texture sheet's `style.measures`; `size_px` (default 256, large 512, small 64 or 128, at most 1,024, powers of two); `per_prop` (usual 1 to 2); `alpha` (cut-out only, on or off) | "Textures" |
| `wear` | the three tiers (as built, abandoned, ruined) in a line each, and the conditions `pristine` and `ruined` | "Textures" |
| `scale` | `player_m` 1.83, `player_u` 6, `export_unit` `"m"`, and the pack check's `longest_u` 100 and `shortest_u` 0.2 named as `rules/packs.toml`'s | "Size and scale" |
| `model` | the glTF rules: file types, triangles only, no animation, skin, lights or cameras, `up` `"+Y"`, `front` `"+Z"`, the origin by mount, and the manifest flags (`solid`, `indoors`, `column`, `upside_down`, `front`) with what each means | "Built so the generator can place it" |
| `kinds` | per kind stock places at least five of: `models`, `height_m`, `width_m`, `depth_m`, `mount`, `solid` (`solid`, `partial` or `passable`) from PROP_STYLE's size table; `triangles` `{median, p90, max, classic_median, classic_max}` (`null` where the guide shows a dash) and `texture_px` from PROP_BUDGETS' "By kind" | the two tables |

The prompt block stays in `PROP_STYLE.md` as prose to paste. The "most wanted" kinds list is left out: it is a reading of the packs on one day, not the style.

## `docs/BRIEF_FORMAT.md`

The format for a reader outside this repository. It says:

- what the folder holds, file by file, and which files are new in format 1;
- every field of `brief.json`, `props.json` and `styles/art_style.json`: meaning, type, unit and source, as the tables above;
- the format number: it goes up when a field is removed or renamed or its meaning or unit changes; a new field doesn't raise it, and a reader ignores fields it doesn't know;
- what the brief doesn't promise: the Props are what the sampled plans ask for (`--seeds`), not every build; wing tags are missing; the theme's flags are not in format 1;
- how to refresh the fixture.

It links [`docs/PROP_STYLE.md`](../../../../PROP_STYLE.md), [`rules/packs.toml`](../../../../../rules/packs.toml) and the pack format in [`packs/__init__.py`](../../../../../packs/__init__.py) rather than restating them.

## The fixture

`tests/fixtures/brief/tomb/` holds the tomb brief's four data files: `brief.json`, `props.json`, `slots.json` and `pack.toml`, from `python scripts/texture_brief.py --theme tomb` (8 seeds, 16 rooms). Not `brief.md` (its wording may change freely), the templates (6 MB of pictures) or the check script (a copy).

Tomb because it reaches the most of what the brief gathers: a palette that holds in every zone, a decor layer of its own (`layers/tomb.toml`), `[[when]]` recipes and Dressings, and a texture set with laid walls.

**The test** is `tests/test_theme_brief.py`, one test marked `slow`: it runs the script's `main` into `tmp_path` and compares the four files with the fixture (the JSON files parsed, `pack.toml` as text), naming the first field that differs and the command to refresh. It takes about 50 s, so it runs in the full tier only, not the quick tier or the push run. Why it is warranted: phase 4d's steps 3 to 7 move the palettes, the recipe rows and the theme lists out of the code. A move that changes one value builds the same bytes wherever no corpus case draws that theme's material, so the corpus doesn't catch it; this test does, at the step that made it, and phase 4d's "Done when" ("the brief fixture is unchanged between step 1 and step 8") is then this test passing at step 8.

**Refreshing it** is for a change that means to change a theme's look data (a palette, a recipe, a decor recipe a tomb room takes): run the command to a scratch folder, copy the four files over, and say why in the commit. The test's message prints that command.

**Its bytes** are measured on this machine's kind, as every hash here is ([`docs/LESSONS.md`](../../../../LESSONS.md), "A build's bytes depend on the processor and the system"): `slots.json` carries numbers measured on painted pictures. The test is `slow`, so the Linux push run never runs it.

## Running the tasks

- **One step branch.** The lead makes `agent/s469` from master. Task 1 runs on it. Tasks 2 and 3 then run side by side, each in a worktree forked from it (`./scripts/new-worktree.ps1 -Branch agent/s469-<n> -BaseBranch agent/s469`); their files don't meet (task 2: code, the fixture and the test; task 3: the format doc). The lead merges them back into `agent/s469`, task 2 first, then into master as one merge.
- **Commits are `Move:`** in the plan's sense: they change no build. None changes `scripts/equiv.py`, `check_commits.py`, `check_parts.py` or `lint.py`. `python scripts/equiv.py check --fast` passes before each.
- **Beside phase 5.** S-468's step branch edits `scripts/parts.toml` in the `shapes` part, the `routing`, `sqlexport` and `eqmap` lines and the known list; task 2 adds one line in the `app` part, far from those, so the two merge without a conflict.
