# P-9 Engineering — design (living)

This is how the project is tested, checked and run today. It was checked against the code at master `c282884` (2026-12-21,
after re-architecture phase 4). Shell and Windows traps are in
[lessons-learned "Environment / tooling"](../../LESSONS.md#environment--tooling-windows--powershell).

## Tests

[`pytest.ini`](../../../pytest.ini) runs `-n auto --dist worksteal`. `-n auto` takes 80% of the cores (9 of 12) and leaves the rest
for you ([`tests/conftest.py`](../../../tests/conftest.py) `pytest_xdist_auto_num_workers`). There are two markers: `slow` (a build-level property, a
pipeline run, or anything that takes 10 s or more at the timed worker count) and `gate` (a sweep of many
builds through the gate). The Hypothesis profiles are in [`tests/conftest.py`](../../../tests/conftest.py): default (derandomised),
`quick` (25 examples) and `thorough` (5 times the default; a test with its own example budget scales it the same way, [step 95](slices/S-95-steady-tests/tasks.md)). A sweep is one test per case, so no single test runs
much past 25 s ([steps 81](slices/S-81-split-sweeps/tasks.md) and [88](slices/S-88-speed-tidy/tasks.md)).

| Tier | Command | When | Size (measured 2026-12-20 at 9 workers, alone) |
|---|---|---|---|
| Quick | `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` | every edit | about 580 s, 6111 tests, 6.7 GB |
| Full | `python -m pytest tests/ -q` | once, alone, at a task's close | about 4060 s, 8550 tests, 13 GB |
| Gate | `python -m pytest tests/ -q -m gate` | after geometry, layout or gate changes | about 1770 s, 943 tests |

`EQ_PATH` must point at the RoF2 install for the decor and stock-survey tests. Only one heavy suite runs
at a time per machine, enforced by `scripts/heavy.py run --` (see "Agents and trackers"). Byte checks compare `.eqg` bytes without the 4-byte footer.
`EQ_S3D_BUILD_LOG=<folder>` logs every test build, and `scripts/build_log_report.py` counts the repeats (2.6 % of worker time,
[step 135](slices/S-135-shared-builds/tasks.md)). A new test reuses a shared build where one fits. A `spread` test is dealt to every worker's first block
([step 141](slices/S-141-site-band-split/tasks.md)). The shaft sweep is spread the same way
([step 144](slices/S-144-shaft-test-split/tasks.md)), and shared seed by seed ([step 183](slices/S-183-shaft-sweep/tasks.md)) in pieces of five seeds ([step 195](slices/S-195-shaft-config/tasks.md)). A cost test reads interleaved CPU time, not wall time
([step 147](slices/S-147-timing-flake/tasks.md)).

Speed work on the gate and layout so far:

- The rough gate's corridor continuity floods in array steps
  ([step 153](slices/S-153-continuity-speed/tasks.md)), and its walk surface drops the pairs it can bound first
  ([step 157](slices/S-157-walk-surface-speed/tasks.md)). Its corridor conflicts read floor heights in array steps
  ([step 159](slices/S-159-conflicts-speed/tasks.md)).
- A layout's stair plans are cached per draw ([step 154](slices/S-154-judge-cost/tasks.md)), and a spiral's clearance is tested in one
  array pass ([step 158](slices/S-158-spiral-speed/tasks.md)).
- The outline checks flood and test transitions in array steps
  ([step 163](slices/S-163-outline-speed-2/tasks.md)), number components and test containment cheaply
  ([step 186](slices/S-186-outline-speed-3/tasks.md)), by box columns ([step 204](slices/S-204-outline-speed-4/tasks.md)). A room's faces are read from centroids sorted once
  ([step 212](slices/S-212-room-faces/tasks.md)), all a run's rooms are answered by one batched contains
  ([step 215](slices/S-215-batched-contains/tasks.md)), and a feature room's corners are tested only at diagonal necks
  ([step 221](slices/S-221-feature-check/tasks.md)). The feature room's grid is read by row spans ([step 230](slices/S-230-grid-contains/tasks.md)) and cleared in a window one body's radius wide ([step 234](slices/S-234-grid-clear/tasks.md)).
- An intruder's seat is clash-checked only where it would seat more
  rooms ([step 162](slices/S-162-seat-speed/tasks.md)), and its seat grid is worked in x and y parts, with its clash tests packed
  ([step 179](slices/S-179-seat-speed-2/tasks.md)). A room grid's wall bands and paths check only nearby cells
  ([step 168](slices/S-168-room-layout-speed/tasks.md)), and separating rooms works out each pair's spacing once per call
  ([step 172](slices/S-172-separate-speed/tasks.md)).

Three test bars loosened in the 2026-12-08 batch are back ([step 352](slices/S-352-test-bars/tasks.md)):

- The ground blend lets a shared edge's vertex show two textures only where the ground quads round it hold or show three layers
  (`test_every_ground_meeting_fades`; [step 358](../P-5-look-and-feel/slices/S-358-dry-dirt-edge/tasks.md) also
  allows a seam on a quad whose corners show three).
- A library floor's wrap is judged on the art, with no seed (`EDGE_JOINT` is gone): the pack picture's wrap steps no more than its biggest row,
  and so does the varied floor's, except where the art's own joint lies on the edge (`_art_joint`).
- The room corpus keeps its 5.0 MB budget. A Spine or reached mask that is exactly the floor's cells is written once, as `"floor"` (`room_context`).

A room's floor and ceiling height grids are written compactly ([step 405](slices/S-405-room-corpus-size/tasks.md),
`room_context` `VERSION` 2). A row is one string. Each cell is its step in hundredths from the cell above when that cell has
floor, else from the cell to its left, else a whole value; `_` is no floor and `v*n` a run. Reading a grid back gives the same array, NaNs
included, and the corpus stays text that diffs room by room: it went from 4.99 to 2.80 MB, under the unchanged 5.0 MB budget.

## The re-architecture's checks

[`docs/REARCHITECTURE.md`](../../REARCHITECTURE.md) moves code without changing what it builds. Four checks prove it ([step 461](slices/S-461-safety-nets/archive.md)):

- **The corpus**, [`scripts/equiv.py`](../../../scripts/equiv.py): 57 pinned builds. Each is kept in `tests/fixtures/equiv/` as hashes of every archive entry, the archive itself (less its write time), the spec, the sidecar and the `.glb`, plus the gates' verdicts. `check --fast` runs 38 of them in about 200 s: every zone type, both layout engines, a partial rebuild, a replayed edit, the whole pipeline and a generate through the server. `list` gives each case's reason. The hashes hold on the recording machine and on the push run.
- **The part map**, [`scripts/parts.toml`](../../../scripts/parts.toml): which part each module is in (`ai`, `analyzer`, `core`, `exporters`, `generators`, `packs`, `scene`, `server`) and what each part may import. [`scripts/check_parts.py`](../../../scripts/check_parts.py) fails on an import that breaks the map and isn't on the recorded list, and on a folder of modules the map doesn't name. It also fails on a shipped theme's name written into code ([below](#themes-in-their-files)).
- **The commit check**, [`scripts/check_commits.py`](../../../scripts/check_commits.py): a corpus record changes only in a `Behaviour:` commit, and a `Move:` never changes the checks it is judged by. It runs as a git hook (`scripts/install_hooks.py`) and on every push.
- **The push run**, [`.github/workflows/tests.yml`](../../../.github/workflows/tests.yml): the import, commit and lint checks and the quick tier. It runs on Windows with no EverQuest install and with `OPENBLAS_CORETYPE=Haswell`, so its hashes match ([LESSONS](../../LESSONS.md#environment--tooling-windows--powershell)). The lint check, [`scripts/lint.py`](../../../scripts/lint.py), runs ruff over everything and mypy over `core`, `scene` and `packs` ([`mypy.ini`](../../../mypy.ini)), and fails on new findings only.

**The scene** ([step 463](slices/S-463-scene/archive.md)). A build makes a neutral scene ([`scene/`](../../../scene)): meshes, materials, textures by name, models and their placed instances, lights, volumes and markers. It's in generator units with Z up, and it can be saved and loaded as a file. [`generators/to_scene.py`](../../../generators/to_scene.py) makes it, and every output is written from it:

- the `.eqg`, by [`exporters/eq`](../../../exporters/eq), byte for byte what the builder wrote before;
- a glTF 2.0 scene for game engines, by [`exporters/gltf`](../../../exporters/gltf) (`main.py generate --gltf`), with Y up, in metres, and a `collision-colonly` mesh that Godot makes solid;
- the browser preview and the sidecar beside it.

The walk gate and the map files read the scene through [`analyzer/shipped.py`](../../../analyzer/shipped.py), narrowed to the 32 bits a file holds. A shell kept for a partial rebuild stands in only for a mesh with the same `mesh_print`. [`godot/`](../../../godot/README.md) walks an export in Godot 4.8.

**Asset packs** ([step 465](slices/S-465-packs/archive.md)). Props are models from packs: [`packs/`](../../../packs) reads a folder's `pack.toml` and glTF files, measures each model and refuses a bad one by name; two packs of one name are refused. [`scripts/check_pack.py`](../../../scripts/check_pack.py) checks a pack (and `--recipes`, every recipe line has a model). Builds read `packs/fixture/` unless `EQ_S3D_PACKS` names other folders, so the corpus and the tests need no EverQuest install; `EQ_PATH` is read only by the write guard and the offline stock-zone tools.

**Texture art from packs** ([step 466](slices/S-466-texture-packs/archive.md)). A pack may also hold pictures: `[textures]` names a picture for a material by the artist's brief's name and slot (with a liquid's frames and the abandoned and ruined variants), and `[picks]` holds tables that choose a picture by rule. `scripts/check_pack.py` fits each picture to its slot in [`styles/texture_sheet.json`](../../../styles/texture_sheet.json). A build finds a material's art in this order: a pack in `EQ_S3D_PACKS` that names the material, then the Kenney library (itself a pack, `assets/textures/kenney-retro-fantasy/`, its tables in its `pack.toml`), then the painters and recipes; a `procedural` or `placeholder` mode skips the packs. With no sheet pack every build is as before.

**A dungeon's mesh code by family** ([step 467](slices/S-467-mesh-families/archive.md)). `MeshBuilder` in [`generators/geometry.py`](../../../generators/geometry.py) keeps the build's state and the shared planners (the corridor funnel moved to `mesh/passage/route.py` in step 471); the shapes it makes live in [`generators/mesh/`](../../../generators/mesh), one module per family: `pits`, `bridges`, `floors`, `liquids`, `features`, `stairs` and `rooms` (`openings` and `corridors` were emptied into `passage/` and deleted in step 471). Each function takes the builder as `mb`, and each keeps its old name on the class as an alias line, so callers and tests are unchanged. A family module imports nothing of ours at load: it reads geometry's names inside each function, so a test that patches `geometry` still reaches it. [`scripts/check_mesh.py`](../../../scripts/check_mesh.py) lists any family method left on the class.

**The shared planners in `shapes`** ([step 468](slices/S-468-shapes/archive.md)). What layout, the builder and the walk gate must agree on lives in [`generators/shapes/`](../../../generators/shapes), ten modules in the part map's `shapes` part: `routes` (a corridor's waypoints and leg ends), `tops` (feature tops), `measures`, `flights`, `doors` (openings), `spirals`, `bridges`, `pits`, `stairs` (the stair planner, `stair_layout`) and `passages`. `geometry` (with `builder` and `shafts`) re-exports each under its old name, and `MeshBuilder` keeps its alias lines, so callers and tests are unchanged. `passages.passage_shape(c, rooms)` returns a `PassageShape` (kind: bridge, flat, ramp or stair; the rise; the stair's shape name and its risers, flights and landings): the Sidecar's connector record and the maps' stair marks read it. The walk gate takes only `mouth_strips` from `geometry`. Two knots stay in the part map: `shapes.flights` reads `geometry` and `semantics` inside function bodies. A test that patches a moved name must patch it on the `shapes` module that reads it; [`scripts/check_shapes.py`](../../../scripts/check_shapes.py) checks the moves.

**A build's context** ([step 470](slices/S-470-build-context/archive.md)). `MeshBuilder` holds its mesh store and `ctx`, nothing else. What a build keeps besides its mesh is a `BuildContext` on `mb.ctx`: what rooms leave for their corridors and breaches (`reveals`, `plane_runs`, `breach_rims`), the memos (`mouth_cache`, the floor grids, covers and halls), a planned stair's water-column falls (`fall_of`) and the open-well gauge (`well_rec`, `well_last`, `well_measure`). What a corridor hands its parts is a frozen `PassageContext` (`opening`, `doors`, `mouths`, `mouths_done`, `shaft_wall`, `cuts`) that `add_corridor` builds and passes down the funnel as `passage`; a caller outside a corridor (the well gauge, the outdoor dungeon's throat) gets the read-only `NO_PASSAGE`, equal to the old defaults. Both live in [`generators/mesh/context.py`](../../../generators/mesh/context.py), which imports only the standard library; [`scripts/check_context.py`](../../../scripts/check_context.py) checks that no other attribute is set on a builder and that every funnel call passes `passage`.

**A corridor's parts** ([step 471](slices/S-471-passage-parts/archive.md)). Each part of a corridor is its own module under [`generators/mesh/passage/`](../../../generators/mesh/passage): the bodies a leg can be (`straight`, `rough`, `winding`, `stair`, `ladder`, `bridge`), the modifiers per leg (`bends`, `seam`, `junction`), per end (`mouth`, `door_ends`, `reveal`, `opening`, `end_wall`) and between passages (`hidden`). The funnel lives in `route.py`: `add_corridor` builds the `PassageContext` and calls the end modifiers, `_emit_route` splits the route into legs and hands each to its body, and `_add_leg` picks the body for one leg; it calls the parts in a fixed order and holds none of their code. Each part takes the builder as `mb` and keeps its old name on `MeshBuilder` as an alias until phase 5's last step. [`scripts/check_passage.py`](../../../scripts/check_passage.py) checks every function sits in its module and that the funnel calls no part's internals.

**The theme brief** ([step 469](slices/S-469-theme-brief/archive.md)). `python scripts/texture_brief.py --theme <theme>` writes one folder an art tool reads: the texture brief (`brief.md`, `slots.json`, a `pack.toml` to fill in, template pictures, a check script) and, from format 1, `brief.json` (the theme's colours and words by role, their faded versions, its light, the art style) and `props.json` (the Prop kinds the theme's decor rules ask for over sampled plans, with mounts, solid, the asking rules, stock sizes and triangle counts, and the pack limits). [`generators/theme_brief.py`](../../../generators/theme_brief.py) gathers them from the code and rules as they are; the art style is [`styles/art_style.json`](../../../styles/art_style.json). `format` changes only when a field changes meaning or goes; a new field keeps it. The files carry no date or path, so two runs give the same bytes, and the tomb fixture (`tests/fixtures/brief/tomb/`, one slow test) guards the values phase 4d's later steps move out of code. [`docs/BRIEF_FORMAT.md`](../../../docs/BRIEF_FORMAT.md) is the format. Since [step 472](slices/S-472-brief-layouts/archive.md) the folder also holds `layouts/<material>.png`, each material's picture alone at tile size: the layout an art tool repaints, where `templates/` is the same picture marked up for a person. Each slot of `slots.json` names it (`layout_file`, `null` for a liquid) and carries the build's own words for the texture (`words`, the material's description), so a tool needs nothing but the folder. For a texture laid in pieces (dressed stone, brick, a doorway frame's strips, paving in a bond or of irregular stones, cobbles, polished slabs in a bond, a deck, floor boards, a barrel or corbelled vault; [step 474](slices/S-474-brief-structure-more/archive.md) added the last five, with a slanted brick's offsets along its own sides) the brief also writes `structure/<material>.npz` and names it in the slot's `structure_file` ([step 473](slices/S-473-brief-structure/archive.md)): for every pixel the piece it belongs to, its offset in the piece, the piece's size and the distance to the piece's edge, with the joint's width, from the same layout call the painter makes ([`generators/textures/structure.py`](../../../generators/textures/structure.py)). A ribbed and a coffered vault have a structure too ([step 479](slices/S-479-brief-structure-mouldings/archive.md)); they are mouldings over pieces. A ribbed vault's pieces are its web's courses, given under the ribs too; a coffered vault's are its coffers, each one piece with no joint. Such a file holds five more arrays after the eight every file has, and no other texture's file has them: `rib` (the distance from the nearest rib's middle line, or in from a coffer's border), `boss` (the distance from the nearest boss's middle) and three widths (`rib_w`, `rib_foot`, `boss_r`), all the painter's own numbers; [`docs/BRIEF_FORMAT.md`](../../../docs/BRIEF_FORMAT.md) names them. They say where a rib is, not how far it stands. A wall of bones (stacked, set in mortar, a wall of skulls), a brick sill and a knuckle cornice have a structure too ([step 480](slices/S-480-brief-structure-shapes/archive.md)). A bone wall's pieces are its bones and skulls, one piece each, with the ground between them piece 0; a sill's are its seven bricks, with the wall in its shadow piece 0; a knuckle cornice's are its stone lip and each bone end. They come from the painter's own shape functions, called with the painter's seed (`bones_wall` and `knuckle_heads` in [`generators/textures/painters/crafted.py`](../../../generators/textures/painters/crafted.py), split from the code that tones them), so there is one random sequence and not two kept in step. Such a file holds three more arrays after the eight, and no other family's file has them: `relief` (the placeholder's own height, 0 at the ground to 1 at the tile's highest point), `kind` (0 the ground, 1 a skull, 2 a bone, 3 stone or brick) and `hole` (1 in a skull's sockets and nose and a bone's marrow; all zero in a trim). Relief is given for these two families only, whose form is their shape and no more, and it is a guide, not a demand: how a bone is lit, what it is made of and its colour stay the art tool's. A charnel house's shelves and every other trim profile have no structure. A doorway sheet has no structure: it is a pack picture with no recipe. It is geometry only. The pictures this project paints are placeholders; an art tool draws the joints itself from these numbers and decides every height, bevel and light (a bone wall's or a trim's `relief` is the placeholder's, there to be read, not kept), so no art setting is stored here. `slots.json` also gives the stock game's fidelity, `fidelity_bands` ([step 475](slices/S-475-stock-fidelity/archive.md)): the colours a stock texture has and the size of its finest detail, measured by `python scripts/measure_fidelity.py` into each style profile's `textures.fidelity`. It is advice for an art tool; the brief's check does not judge it and no build reads it.

**The "add one theme" test** ([step 476](slices/S-476-add-theme-test/archive.md)). [`tests/test_add_theme.py`](../../../tests/test_add_theme.py) says what "a new theme is one file and no code" means. It copies one made-up theme file (`tests/fixtures/themes/made_up.toml`) to a temporary folder, names the folder in the setting `EQ_S3D_THEMES` (more theme folders, as `EQ_S3D_PACKS` names packs), and runs a fresh process that patches nothing. The process makes six checks in order and prints the first that fails: the theme is offered, a plan keeps it, the spec carries its colours and words, each of its surfaces takes the file's recipe row, it has what the file says it has (its water, its slime, its ladder's wood, the theme it sits beside), and the zone builds and passes the walk gate and the format gate. It was a strict expected failure until [step 484](slices/S-484-theme-list/archive.md) built the list of themes from the theme files. It now passes with no mark, all six checks, and no line of its body changed. The slice's archive lists the five walls it met, each with the phase 4d step that took it down.

**The theme files** ([step 477](slices/S-477-theme-files/archive.md)). A theme's (a Purpose's, the field `dungeon_theme`) colours, words and recipe rows are in one file, `rules/themes/<name>.toml`; the file's name is the theme's, and the 12 shipped themes each have one. A file holds `place` (a whole number, its place in the order of themes, required), `colours_hold` (`"every zone"`, the default, or `"multi-District zones"`), `tint` (the elemental tint that wears the theme's colours, if any), `[colours.<role>]` tables with `rgb` (three whole numbers, 0 to 255) and `words`, `[[surfaces]]` rows (`surface`, `family`, and `params` if any) and `[liquids]`. One loader reads them, [`ai/themes.py`](../../../ai/themes.py), in the `model` part: it imports the standard library only. `themes()` gives the shipped folder's themes and those of every folder the setting `EQ_S3D_THEMES` names (folders separated by `os.pathsep`, read from the environment only, not `.env`), by `place` then name, kept for the process. The loader refuses a file it can't take with a `ThemeError` that names the file and the field: an unknown key, role or surface, a bad colour, two files of one name, two themes with one tint. Two readers build from the files. The palette tables in [`generators/semantics.py`](../../../generators/semantics.py) (`_THEME_PALETTES`, `_DISTRICT_PALETTES`, `_TINT_PALETTES`, `PURPOSE_PALETTES`) are built when the module loads: a theme is in the table its `colours_hold` names, and a tint wears the palette of the theme whose file names it. The recipe book ([`generators/textures/recipes.py`](../../../generators/textures/recipes.py)) is the rows of `styles/texture_recipes.json`, then each theme file's rows keyed by the theme's name (`load_recipes()`; `parse_with_themes` for a caller's own themes); the recipe file holds no theme's rows, only the shared ones and the three tints' own. A row's family and parameter names are the recipe reader's to check, and the rule editor's family `themes` ([`generators/theme_rules.py`](../../../generators/theme_rules.py)) runs both checks on a staged file. So that `semantics.py` can import the loader at its top, [`ai/__init__.py`](../../../ai/__init__.py) imports `ai.schema` only and loads `plan_to_spec` (and with it `ai.expand`, which imports the generators) on first use. A theme a folder of the setting adds gets its colours and its surfaces' recipes with no code. What else a file holds is the next paragraph.

**What a theme has** ([step 478](slices/S-478-theme-flags/archive.md)). Code no longer asks which theme it is; it asks what the theme's file says it has. Besides its colours and surfaces, a file may hold: `[liquids]` (`water` and `slime`, each a liquid look; no other kind is taken); six flags, each true or false, absent meaning the first value given here: `islands` (no), `lava` (no), `sump_slime` (no), `torchlit` (yes), `dug` (no), `races_dig` (no); `profile` (a measured style profile's name); `[wood]` (the ladder's wood: a `painter`, and an `rgb` for planks); `beside` and `against` (lists of themes it may sit next to, or stands against, as Districts); and `[[pools]]` rows (`room`, `form`, `chance`: a floor pool of its own in a room type). The loader refuses a value it can't take, naming the file and the field; whether a look, a painter, a profile or a room type is one that exists is the rule editor's check ([`generators/theme_rules.py`](../../../generators/theme_rules.py)). The Python tables keep their names, and each is built from `ai.themes.themes()` when its module loads, in the files' `place` order, holding only the themes whose file names the field:

| The file's field | The table built from it | Module |
|---|---|---|
| `[liquids]` `water`, `slime` | `WATER_BY_THEME`, `SLIME_BY_THEME` | [`generators/liquid_looks.py`](../../../generators/liquid_looks.py) |
| `islands`, `sump_slime`, `torchlit` | `ISLAND_THEMES`, `SUMP_SLIME`'s themes, `_UNLIT_THEMES` | [`generators/semantics.py`](../../../generators/semantics.py) |
| `lava` | `LAVA_DISTRICTS`; `LAVA_THEMES` | `generators/semantics.py`; [`generators/wilderness/matrix.py`](../../../generators/wilderness/matrix.py) |
| `[[pools]]` | the theme's own rows of `FLOOR_POOLS` (the any-theme and lava rows stay in code) | `generators/semantics.py` (`_floor_pools`) |
| `beside`, `against` | `_NEXT_PAIRS`, `_CONTRAST_PAIRS`, and from them `COMPATIBLE`, `CONTRASTS` | [`generators/districts.py`](../../../generators/districts.py) |
| `dug`, `profile` | `_DUG`, `PURPOSE_PROFILE` | [`ai/expand.py`](../../../ai/expand.py) |
| `[wood]` | `LADDER_WOOD` | [`generators/ladder.py`](../../../generators/ladder.py) (`_ladder_wood`) |
| `races_dig` | the races that dig their climbs as pit ramps (`_digging_races`; a race's home theme is still `rules/topology/themes.toml`) | `generators/geometry.py` |

A pair holds when either file names it. A wood no painter can paint is left out, and its theme takes the Site timber. So a theme a folder of the setting adds gets all of these from its file with no code. Nothing is left that a theme can't get from its file: its place in the list of themes comes from the file's `place` too ("The list of themes", below). A theme is added by its file alone, as [`tests/test_add_theme.py`](../../../tests/test_add_theme.py) proves: a plan that names it keeps it, and it may have a row of its own in the rule files keyed by theme. The theme names still in quotes in code are the style profile `"cave"` in `generators/layout.py`, which is a profile's name, not a theme's, and the rest (a room type named `warren`, word maps in `ai/edits.py`, example text in error messages, docstrings), which are in the [step 481 archive](slices/S-481-theme-defaults/archive.md#decisions), decision 10, for step 7 to rule on.

**A theme with no row** ([step 481](slices/S-481-theme-defaults/archive.md)). Eight tables under `rules/` that a build reads have a row for each theme, and a theme with no row in one still builds. `rules/rooms/purposes.toml` names its default by name, a top-level key above its first table: `default = "fortress"`. It is a theme that has a table there, not a table of its own, because every table under `[purposes]` is a Purpose a District can be drawn as. `parse_purposes` ([`generators/purposes.py`](../../../generators/purposes.py)) refuses a `default` that is no string or names no table; with a default, a theme of the list with no table is not refused. `Purposes.theme(name)` gives the theme's own table, else the default's as a copy under the asked name, and `kind_types` asks through it. So a theme with a file and no purposes table is built with the default's room types (entrance, climax, hub, arc, tint and kinds) under its own name. The other seven, as their readers do it:

| Table | A theme with no row |
|---|---|
| the topology theme map (`rules/topology/themes.toml`) | takes the `default` entry: its rule set, and no layers of its own |
| `[doorways]` (`rules/doors/themes.toml`) | takes the `default` list of doorway textures |
| the scales' `[themes]` (`rules/rooms/scales.toml`) | has no Layer of its own: a room keeps the `[default]` Layer and its race's, kind's and type's |
| decor `[weights.themes]` (`rules/decor/rooms.toml`) | has no Weights of its own: a room keeps `[weights.default]` and its other Layers' |
| decor layers (`rules/decor/themes.toml`) | has none of its own: its race's and the request's still stand |
| decor `[themes]` Sets (`rules/decor/sets.toml`) | has none of its own: a room takes its race's and zone type's Sets, then the neutral Set |
| lights `[purpose]` (`rules/lights/districts.toml`) | has no light of its own: each room keeps its room type's light, and the brief lists none |

Scales, decor, Sets and lights get no default row: a row would be a new value where today a room keeps its own, so "no row" there means the theme adds nothing. The import order is a rule. `generators/semantics.py` reads the purposes file plainly when it loads (`_purpose_tables`, which never refuses; `DEFAULT_ARCHETYPE` is the file's `default`, or its first table's name when it names none) and builds `ARCHETYPES` in the module's body: the file's tables in the file's order, then each theme of `ai.themes.themes()` with no table, in `place` order, as the default's Archetype under the theme's name. `generators.districts` imports `semantics` and builds `PURPOSES`, `COMPATIBLE` and `CONTRASTS` from `ARCHETYPES` when it loads, leaving out a pair with an end that has no Archetype; so the default Archetype must be in `semantics.ARCHETYPES` before then, whichever module is imported first, and must not be added by a later call. A name that is no theme at all still becomes the default by name (the three `ARCHETYPES.get(name, ARCHETYPES[DEFAULT_ARCHETYPE])` fallbacks). The check is `leaning(names=None, rules_dir=None)` in [`generators/theme_rules.py`](../../../generators/theme_rules.py): for each table of `THEME_TABLES`, the themes with no row, read with `tomllib` and no reader. `python scripts/theme_defaults.py` prints it, one table a line (what no row means, then who leans on it), and exits 0. For the shipped themes: none leans on purposes, topology, doorways, scales or lights; `tomb` and `cave` have no decor Weights; the other ten have no decor layer; all 12 have no Set. [`tests/test_theme_files.py`](../../../tests/test_theme_files.py) pins that answer, so a shipped theme that loses its purposes table fails a test by name.

**The list of themes** ([step 484](slices/S-484-theme-list/archive.md)). The list of themes is built from the theme files. `VALID_DUNGEON_THEMES` in [`ai/schema.py`](../../../ai/schema.py) is the names of `ai.themes.themes()`, taken when the module loads: the shipped folder's files, then those of each folder `EQ_S3D_THEMES` names, in `place` order (then by name). No theme's name is written there. It is one `list` kept for the process, and every reader imports it by that name: the plan's check, the six rule-file checks (purposes, scales, decor, the topology theme map, doors and tags), the rule editor's pick lists, the command line's `--dungeon-theme` and the server's `/api/controls`. So a theme file in a folder the setting names is offered everywhere with no code and may be given a row of its own in those rule files; a row under a name no file has is still refused. The web page holds no list of its own: it fills its Theme list from `/api/controls`, on a local server and on Pages alike. The Pages bundle ([`scripts/build_pages.py`](../../../scripts/build_pages.py)) carries `rules/themes/` and runs the same server code in the browser, where the setting is never set, so Pages offers the shipped themes. The loader reads the folders once per process, so a theme file added while a process runs shows after a restart. A folder the setting names that is not there stops the first import of `ai/schema.py` with a `ThemeError`. The suite tests the shipped themes: [`tests/conftest.py`](../../../tests/conftest.py) drops the setting before anything of ours is imported, and a test that needs it sets it itself. For the shipped files the list is the same 12 names in the same order as when it was written out, so no build changed. [`tests/test_theme_list.py`](../../../tests/test_theme_list.py) holds the list, the server's listing, the command line's choices, the bundle's file rules and, in a fresh process with the setting, every reader to the files; the "add one theme" test passes with no mark. Two written copies of the names remain, on purpose: `THEMES` in [`scripts/grid_score.py`](../../../scripts/grid_score.py), which is in another order (the order of its jobs and of its recorded tables; `--themes` takes any name), and `_SHIPPED` in [`tests/test_theme_files.py`](../../../tests/test_theme_files.py), the one pin of the shipped names and their places, so a shipped file whose `place` moves fails a test by name. Phase 4d step 7 ruled on those two and on the names still in quotes that the [step 481 archive](slices/S-481-theme-defaults/archive.md#decisions)'s decision 10 lists (less the list itself). The two copies stay: `scripts/` and `tests/` are tools in no part, a case list names the builds it makes, and the check below does not read them. In the product's modules no constant is a theme compared by name; ten equal a theme's name and are another thing's, and they are recorded with what each is.

<a id="themes-in-their-files"></a>**The checks that keep themes in their files** ([step 485](slices/S-485-theme-checks/archive.md)). Three checks stop a theme's name being written back into code.

- **The part check fails on a theme's name.** `python scripts/check_parts.py` fails on a string constant that is a shipped theme's name, in every module of the part map's `folders` (`ai`, `analyzer`, `core`, `exporters`, `generators`, `packs`, `scene`, `server`) and in `main.py` (the map's `theme_also`). The names are the file names of `rules/themes/*.toml` (the map's `theme_files`); no theme file is read and the check writes no name. A name is a string constant whose whole value is a theme's name, or whose value split on spaces and commas is names and nothing else; the pieces of an f-string count. Not a name: a docstring or any other string that is a statement of its own, a comment, a name inside longer text (example text in an error message, a material's words), and a name built at run time. Not read: `scripts/`, `tests/`, `web/src/`, the rule files, and the folders `EQ_S3D_THEMES` names. A constant that equals a theme's name and is the name of something else is recorded at the end of [`scripts/parts.toml`](../../../scripts/parts.toml) as a `[[theme_names]]` table: the module, the name, how many there are and what the name is there (`what`, required). The count is the guard: one more than recorded fails (`NAME`), one fewer fails (`GONE`), each with the file and its lines. The list is written by hand; `--write` and `--record-new` never touch it. Six tables hold ten constants today: `cave` three times in `generators.layout` and once in `analyzer.style_builder` (a style profile's name), `warren` three times in `generators.semantics` (a room type's name), `cave` once in `generators.textures.factory` (a word looked for in a material's description), and `tomb` and `temple` once each in `ai.edits` (words a person types for a room type). None is a theme compared by name. Seven of the ten are under `generators/`, so the phase's "finds no theme name under `generators/`" is read as: the check exits 0 and every recorded line is another thing's name with its reason. The files phase 5 holds have no such constant. `python scripts/check_parts.py --list` prints each table; the push run runs the check.
- **Every theme has every colour role and every surface.** [`tests/test_theme_files.py`](../../../tests/test_theme_files.py) holds every shipped theme to every colour role any shipped theme lists (today `floor` and `wall` in all 12; the test names no role, so a `ceiling` colour in one file fails until all have one). It holds every `<theme>_<surface>` to a recipe of a family the recipe book has: the theme's own row where its file has one, the book's fallback where it has none. 15 of the 36 take the fallback and are pinned by name (`_NO_ROW`): the floor, wall and ceiling of `war_city`, `warren`, `corrupted_sanctum` and `mine_delve`, and the ceiling of `lava_forge`, `ice_keep` and `cave`. A row added to a theme file edits the pin in the same commit.
- **A pack of texture sheets leaves the world mesh alone.** [`tests/test_pack_sheet_build.py`](../../../tests/test_pack_sheet_build.py) reads the terrain file of its two builds (a plain dungeon at seed 7, with no sheet pack and with a pack that replaces one wall sheet) and holds the positions, each triangle's corners and each triangle's material name equal, exactly and in order. It covers no themed zone and no pack that replaces every surface.

A corridor with a set number of steps, a ladder through a hatch and a fifth of `layout.py` are in no case; their own tests guard them.

Two more workflows run on a push to master. [`.github/workflows/pages.yml`](../../../.github/workflows/pages.yml) builds the browser-only site
(`scripts/build_pages.py`), checks in headless Chromium that a dungeon generates and draws (`scripts/pages_smoke.py`) and deploys it to
GitHub Pages. [`.github/workflows/textures.yml`](../../../.github/workflows/textures.yml) fails when the committed texture pictures no longer match the
generator (`python scripts/texture_gallery.py --check`).

## Reproducibility

Seeds are 31-bit. Stable sub-seeds use `zlib.crc32` of their parts, never Python's salted
`hash()`, which changes from run to run. A build records the seeds it used in the sidecar and in `<name>.request.json`. Pinned
seeds are never swapped. A test ([`tests/test_build_order.py`](../../../tests/test_build_order.py)) checks that a zone builds the same alone
as after other builds in the same process.

## Safety

- The server binds `127.0.0.1:8000`, with an explicit CORS list (the page's two ports, 8000 and 5173, on
  `127.0.0.1` and `localhost`), and runs with `reload=False`.
- Every write goes through `core/paths.OutputRoot`. It resolves paths and keeps them inside the
  output root (stripping a `\\?\` long-path prefix that Windows can leave under a race), and removes trees without following
  junctions. An output folder inside or over the EQ install is refused.
- File routes check each path segment with `fullmatch`.

## Agents and trackers

- Each agent gets its own worktree (`scripts/new-worktree.ps1 -Branch agent/<scope>`), torn down from the
  main checkout with [`scripts/remove-worktree.ps1`](../../../scripts/remove-worktree.ps1). A bare `git worktree remove` follows the
  `node_modules` junction into the main repo, so don't use it.
- Card-format specs: `tasks.md` is an index (checkbox, Card, Type, Size, Depends, Owns), and each card
  says what to do and holds a one-line Result. Evidence goes in commits with a
  `Task: <spec>/<n>` trailer. `python scripts/task_status.py` lists the ready tasks and which can run
  side by side.
- The integration state ([`ROADMAP.md`](../../../ROADMAP.md), [`README.md`](../../../README.md), [`OPEN.md`](../../../OPEN.md), and the pillar `PLAN.md`,
  `DESIGN.md` and `OPEN.md` files) is written only in the integration step, from the main
  checkout (single writer, no exceptions). A slice closes only when its pillar's `DESIGN.md`
  describes what it added and its follow-ups are in `OPEN.md` ([`AGENTS.md`](../../../AGENTS.md), "Closing a slice").
- [`scripts/task_status.py`](../../../scripts/task_status.py) finds slices under `docs/pillars/*/slices/` by folder, short or old spec
  name. It lists ready agent tasks and, separately, ready human tasks as "waiting on the user".
  `--check` flags a slice that its pillar's `PLAN.md` or [`ROADMAP.md`](../../../ROADMAP.md) doesn't link, an archive whose
  follow-ups no `OPEN.md` links, and an open-item ID that no `OPEN.md` has. `--note` finds trailers
  under any of the slice's names.
- [`scripts/heavy.py`](../../../scripts/heavy.py) `run -- <command>` runs heavy jobs one at a time. It holds an OS file lock on `heavy.lock` in the
  main checkout's `.git` (shared by every worktree, and released if the process dies), writes the holder
  to `heavy.holder.json`, and logs every start, wait and end in `heavy.log`.
- [`scripts/check_links.py`](../../../scripts/check_links.py) checks every relative Markdown link and anchor. `--mentions`
  also checks plain doc paths in docs and code comments.

## Performance (what costs what)

- A PFS archive's entries are read where they sit, without copying the archive's tail
  ([step 64](slices/S-64-test-hygiene/tasks.md)). The zone list reads each name block in place too
  ([step 68](slices/S-68-speed-flakes/tasks.md)).
- Every reader of a parsed TER reads `TerFile.column`. With decor off, writing the map files takes about a tenth
  of a dungeon's generate and under a quarter of a wilderness's, because the map writer reuses the bowl report's walk
  surface ([step 56](slices/S-56-generate-speed/tasks.md)).
- A decor build's cut check judges the floor and Props as the gate reads them, and the gate reuses that
  floor and Prop verdict when the bytes and Placed list match, so a room-graph decor build works out
  its walkable floor once ([step 49](slices/S-49-decor-cost/tasks.md)). An outdoor dungeon's Placed
  list also holds vegetation and Sites. `check_room_props` keeps its verdict per walk surface and reads only
  the Props in the room graph, so that gate reuses it too ([step 56](slices/S-56-generate-speed/tasks.md)).
- Dense trees add about 1.25 s to a huge wilderness with Sites, built alone. The tree timing tests compare the median of five
  alternating none/dense CPU-time pairs, so machine load lands on both halves ([step 96](slices/S-96-cheaper-trees/tasks.md)).
- Footprint clips skip pairs that are provably apart, and the GLB's extra meshes skip trimesh's hashing, so a rough room draws in about 45 ms
  ([step 113](slices/S-113-draw-speed/tasks.md)). Coverage's pair building and inside-solids test are vectorised, and the rough
  gate's seam test takes about half its old time ([step 122](slices/S-122-build-speed/tasks.md)).
- Corridor continuity reads its floors in batches, so the rough gate takes about 14 s over five 30-room seeds ([step 127](slices/S-127-gate-speed/tasks.md)).
  Local adjacency reuses the walk surface's seam answers, about 9.5 s ([step 132](slices/S-132-adjacency-speed/tasks.md)), and the outline checks
  read face boxes once and test containment in batches ([step 138](slices/S-138-outline-speed/tasks.md)).
- Tree coverage keeps pixel lists and fills a raster only when read ([step 176](slices/S-176-tree-cost/tasks.md)), and drops canopy pairs before listing
  their pixels ([step 188](slices/S-188-tree-cost-2/tasks.md)). The footprint check labels the free ground once
  ([step 211](slices/S-211-tree-tests/tasks.md)), by its rows' walkable runs ([step 222](slices/S-222-dense-trees/tasks.md)), and measures each model's opening once ([step 235](slices/S-235-tree-coverage/tasks.md)).
- A parsed TER keeps its vertex and polygon blocks as numpy record arrays. Its `vertices` and
  `polygons` build Python objects only when read, and array readers (`TerFile.column`, the walk
  gate's `build_walk_surface`) never build them ([step 52](slices/S-52-tidy/tasks.md)).
- A 30-room cave Graph Draw takes about 3.2 s ([step 29](../P-5-look-and-feel/slices/S-29-cave-clumps/tasks.md)). A rough 30-room build took about 32 s
  ([step 8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md)), before `6e10e38` ([step 28](slices/S-28-test-speed/tasks.md)) moved the gate's hot loops onto arrays.
- Outside the gate a sweep build is dominated by decor placement, map outline and outline
  containment ([step 28](slices/S-28-test-speed/tasks.md)).
- The slowest generates are outdoor-dungeon Draws (a 30-room `ice_keep` took 223 s, [step 19](../P-7-engaging/slices/S-19-quality/tasks.md)).
  [Step 33](../P-2-traversable/slices/S-33-layout-repair/tasks.md) measured where generate time goes (decor 44%, finish 28%, gate 16%, plan 6% over
  210 generates) and stopped there, parked.
- A raced plan's time went on the goblins' pit ramps: the intruder seat re-plans every dug climb at each seat it counts.
  The pit's draw now drops its repeats with the same float expressions ([step 362](slices/S-362-plan-speed/tasks.md),
  raced drawn seeds 2001-2010 from 27.8 to 14.9 s). A seat counts a pit by its square alone: `_pit_fit` screens the
  shaft and lap count in numpy, draws exactly only within a band of a test's line (`PIT_SCREEN_*`), and draws the pit
  once whole ([step 376](slices/S-376-seat-count/tasks.md), from 14.6 to 11.7 s). Every spec stays byte-identical.
- Step 154's shape memo already plans each route once per room state, so what is left of the seat's cost is new states: each
  trial seat moves the intruder's rooms, so its breach routes are new plans. The two real repeats are gone: a stair's
  candidates are memoised on what they read (`_stair_candidates`), and an open well's `well_gaps` are drawn once for
  `well_drop` and `_part_open` ([step 379](slices/S-379-route-reuse/tasks.md)).

## Docs

| Doc | Holds |
|---|---|
| [`GOALS.md`](../../../GOALS.md) | what the project is for and the priorities now; the owner sets it |
| [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md) | the pipeline, the IR, the module map, the north-star rules, the glossary |
| [`docs/REARCHITECTURE.md`](../../REARCHITECTURE.md) | the re-architecture plan: the neutral scene, the exporters and asset packs, phase by phase |
| [step 347's design review](slices/S-347-design-review/design.md) | a review of the code as built on 2026-12-07 with ten ranked proposals; `python scripts/design_metrics.py` reruns its measurements, read only. Which proposals run is its [decision 4](slices/S-347-design-review/archive.md#decisions) |
| [`docs/STYLE.md`](../../STYLE.md) | house rules for docs: IDs, references and links, plain language |
| `docs/pillars/<pillar>/` | `PLAN.md`, `DESIGN.md` (living), `DECISIONS.md`, `OPEN.md` |
| [`OPEN.md`](../../../OPEN.md) | every open item, one roll-up |
| [`SOMEDAY.md`](../../../SOMEDAY.md) | open items parked because no current priority needs them |
| [`ROADMAP.md`](../../../ROADMAP.md) | one page: in flight, next, every slice with its status, the Done table |
| [`docs/acceptance/`](../../acceptance/README.md) | the manual 3D checklists: the shared one and one file per slice |
| [`AGENTS.md`](../../../AGENTS.md), [`docs/LESSONS.md`](../../LESSONS.md) | always-on rules and lessons for agents, whatever the tool; [`CLAUDE.md`](../../../CLAUDE.md) imports both |
| `docs/pillars/<pillar>/slices/` | one folder per slice (a step's spec) |
| [`docs/umbrella/`](../../umbrella/requirements.md) | the umbrella spec: product requirements and the original design |
| [`history/`](history/README.md) | the legacy task board, the dormant Kiro agent prompts, the old roadmap |
