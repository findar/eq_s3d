# Design — S-486 The brief reads the theme files

Requirements: [`requirements.md`](requirements.md). Tasks: [`tasks.md`](tasks.md). Read against master `43bd3521` (2026-12-23, phase 4d with step 7 merged and waiting on its close). Line numbers are that day's.

## What the brief reads today

`python scripts/texture_brief.py --theme <theme>` draws `--seeds` plans (8 by default), and two modules write one folder from them ([`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md)):

| Module | Writes | Takes from the theme |
|---|---|---|
| [`generators/theme_brief.py`](../../../../../generators/theme_brief.py) | `brief.json`, `props.json` | `colours` from `semantics.PURPOSE_PALETTES[theme]` (line 57); `colours_hold` from whether the theme is in `semantics._THEME_PALETTES` (line 61); `faded` from `semantics._desaturate` at `semantics.VARIANTS` levels 1 and 2; `light` from `semantics.PURPOSE_LIGHTS` |
| [`generators/textures/brief.py`](../../../../../generators/textures/brief.py) | `slots.json`, `pack.toml`, `brief.md`, the pictures and structure files | nothing by name: every material the sampled plans' specs hold (`collect`, line 38), each with its recipe as the recipe book resolves it |

The recipe book has read a theme's surface rows from its file since step 3 ([step 477](../S-477-theme-files/archive.md)), so `slots.json` already reads the theme files. What is left is the four lines of `theme_brief.colours`.

`PURPOSE_PALETTES` and `_THEME_PALETTES` are built when `generators/semantics.py` loads, from `ai.themes.themes()` (`_file_palettes`, line 1180): a theme's `colours` as `{role: ((r, g, b), words)}`, in one table or the other by its `colours_hold`. So the values the brief writes are the files' today, by way of `semantics`.

## The read

`theme_brief.colours(theme)` finds the theme among `ai.themes.themes()` by name and takes:

- **`colours`** from the file's `colours`: each role's `rgb` and `words`.
- **`colours_hold`** from the file's `colours_hold`, as written (`ai.themes.HOLDS`: `"every zone"` or `"multi-District zones"`).
- **`faded`** as today: the floor and the wall at levels 1 and 2 through `semantics._desaturate` and `semantics.VARIANTS`. That is the code that fades a District's colours, not a table of themes, and the brief gives what a build registers.
- **A theme with no colours, or no theme:** `{}`, `""` and `{}`, as today.

`light` is not touched: it comes from [`rules/lights/districts.toml`](../../../../../rules/lights/districts.toml) through `semantics.purpose_light`, a table keyed by theme that stays with its reader ([step 481](../S-481-theme-defaults/archive.md)).

**Roles.** The file may list seven roles (`ai.themes.ROLES`); the code reads `floor` and `wall`, and no shipped file lists another. `colours` gives every role the file lists, in the order of `ROLES`. Today that is `floor` then `wall` for all 12, the bytes the brief writes now. When content work gives a theme a `ceiling` colour, the brief carries it with no code: a new key of `colours`, which the format allows without a new number. `faded` stays the floor and the wall, since those are what a build fades. The other choice, the floor and the wall only whatever the file lists, keeps the format doc's line that unread roles are not in the brief; the lead rules ([`archive.md`](archive.md)).

**The import.** `generators.theme_brief` is in the `app` part and `ai.themes` in `model` ([`scripts/parts.toml`](../../../../../scripts/parts.toml), lines 126 and 364); `app` may import every part, so `python scripts/check_parts.py` passes with no recorded line. `theme_brief` still imports `generators.semantics` for the fade and the light.

**The same themes.** `ai.themes.themes()` is kept for the process, and `semantics`'s tables were built from that same answer, so a theme a folder of `EQ_S3D_THEMES` adds is in both. The brief of a made-up theme comes out the same either way.

### The proof

The plan's: "The fixture from step 1 must come out the same; that is the proof, with no new test."

- [`tests/test_theme_brief.py`](../../../../../tests/test_theme_brief.py) writes the tomb brief and compares `brief.json`, `props.json`, `slots.json` and `pack.toml` with [`tests/fixtures/brief/tomb/`](../../../../../tests/fixtures/brief/tomb/brief.json), value for value. It is a `slow` test, so the quick tier does not run it: the task runs it by name.
- The tomb's colours hold in every zone. Four themes' hold in multi-District zones only (`war_city`, `warren`, `corrupted_sanctum`, `mine_delve`), and the fixture covers none of them. So the task also writes `brief.json` for each of the 12 themes and for no theme, before and after, and holds the bytes equal. That is a scratch check named in the commit, not a new test.

The fixture has changed on purpose since step 1 (`45625ad`, the commit that added it): steps 472 to 475 and 480 added fields in `Move:` commits, and two `Behaviour:` commits changed the tomb's look (`3fb1285`, a carved panel's sides; `8aca431`, [step 482](../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)'s ceiling of roof slabs). So "unchanged between step 1 and step 8" is read as "unchanged by step 8's read": task 1's commit edits no file under `tests/fixtures/brief/`, and the test passes on it.

## What a sample misses

`collect` names a material once some sampled spec holds it, so the list depends on `--seeds`. Measured at `43bd3521`, the 12 themes with the default rule set and 16 rooms, seeds 1 to 32 (the tomb to 16):

| Theme | Materials at 8 seeds | At 32 | What the first 8 miss |
|---|---|---|---|
| `tomb` | 14 | 15 | `craft_ossuary_shelves_wall`, first drawn at seed 15 |
| `warren` | 8 | 9 | `doorway_wall_wood_trimsheet_wall`, first drawn at seed 12 |
| `corrupted_sanctum` | 8 | 9 | `doorway_floor_stone_trimsheet_wall`, first drawn at seed 12 |
| `fortress`, `war_city`, `temple`, `wizard_lair` | 10, 8, 8, 9 | the same | nothing |
| `mine_delve`, `sunken_ruin`, `lava_forge`, `ice_keep`, `cave` | 13, 9, 7, 7, 4 | the same | nothing; the cave's 32 plans framed no door at all |

Two kinds of pick are behind every miss found:

1. **A role with more than one look.** [`rules/materials/materials.toml`](../../../../../rules/materials/materials.toml) has looks (what a surface is made of), roles (a need, with the looks that fill it) and asks (a room asks for a role where its facts hold). `[roles.bone_wall]` lists four looks and is picked once for each District, from a hash of the seed (`materials._pick`). A tomb's ossuary asks for it. The tomb's 8 plans picked three of the four.
2. **A doorway frame.** A frame stands only where the rules keep a Door_Spot, and takes the theme's first doorway picture that neither room's wall draws (`transitions.doorway_material`, from `[doorways]` in [`rules/doors/themes.toml`](../../../../../rules/doors/themes.toml)). In a warren and a corrupted sanctum a frame is rare, so 8 plans may hold none.

### What lists the looks a theme can pick

| Where | Lists | Today |
|---|---|---|
| `rules/materials/materials.toml` `[roles.<name>]` `looks`, and `[[roles.<name>.by]]` | the looks that fill a role, by theme, race, zone type or element | five roles; two have more than one look: `bone_wall` (four) and `polished` (two, and two others for a temple) |
| the same file's `[[ask]]` | which rooms ask for a role | four asks: a tag of `ice`, `fire` or `water`, and a tomb's ossuary. No ask names `polished`, so no room reaches it |
| a topology rule's node `look` | one look by name, for a room a rule makes | no shipped rule set names one |
| `rules/doors/themes.toml` `[doorways]` | each theme's doorway pictures, best first, then the default's | two pictures a theme. None of the walls tried (each theme's own wall and rock wall, the shared dungeon walls) draws a doorway picture, so a frame takes the first |
| `rules/themes/<name>.toml` `[[surfaces]]` | the recipe of the theme's own floor, wall and ceiling | one row a surface: nothing to pick |
| `rules/walls/*.toml` | how a wall is shaped (built, hewn, rough) | no texture of its own to pick; the tomb's rough rock wall (`tomb_rock_wall`) is in its 8 plans |

So the looks a tomb's roles can pick that its brief lacks are one: the shelved bone wall.

### Can an entry be made without a spec?

An entry of `slots.json` needs a material's name, its base colour, its words and its tile size on the mesh. Everything else (the slot, the recipe, the picture, the average colour, the structure) follows from the name.

- **Name, colour and words** of a look's material come from the functions that register it in a zone: `materials._material` and `_set_material` ([`generators/materials.py`](../../../../../generators/materials.py), lines 342 and 360). They read the look, the zone type and the race, and no room.
- **Tile size** is `builder.material_density(spec, name)`: the theme profile's median for the surface, times the race's scale. It reads the zone's race, and no room.
- **A doorway frame** is `transitions.doorway_material(spec, walls)`: the theme, the picture, and the walls it must not match.

So an entry needs no room and no drawn plan. It does need a zone to be registered in, since those functions write into `spec.materials`, and a bare one serves. Tried at `43bd3521`: the four materials of two bone looks registered on an empty tomb `ZoneSpec` came out with the family, base colour, tile size (24.1 u), words and average colour the fixture holds for the drawn ones, value for value.

What can't be had from the rules alone is **which rooms a theme's plans hold**. An ask tests a room's type, kind, tags and wing. Judged without rooms, every ask that names no other theme could hold, and a tomb's brief would name ice, scorched and wet stone, which a tomb room carries only if a rule tags it.

## Every look a role can pick

The smallest honest design is **the drawn set, plus the rules' remainder for what the drawn rooms asked**:

- The plans are drawn as today, so the brief knows which rooms a theme holds.
- For each drawn room, each role it asks for gives **every** look the role could pick there (`Role.choices(facts)`), not only the one the hash picked.
- Each such look's materials are registered in that room's zone by the build's own functions: the look's surface, and for a wall its `trim` and `cap`. A look's `base` of `dungeon` is the room's own wall, already there.
- The theme's doorway frame is registered by `transitions.doorway_material`, with the walls that zone's rooms and corridors take, in each drawn zone that holds a room that keeps a door: one whose type's table, else its kind's, in [`rules/rooms/transitions.toml`](../../../../../rules/rooms/transitions.toml) says `door = true` (`TransitionRules.wants_door`, the test a build keeps a frame by). A cave's plans framed no door in 32 seeds; if they hold no such room, a cave's brief names no frame.

Nothing is named that no build of the plan can draw: a look is named only where a room that asks for its role was drawn, and a District of some seed picks each choice; a frame only where a room that keeps a door was drawn.

Two functions join [`generators/materials.py`](../../../../../generators/materials.py), beside the ones they share code with (task 2):

- `choices_for(spec, room, rules=None)`: for each surface the room asks a role for, every look that role could pick there. `looks_for` gives the one picked; a room with a look of its own has that one alone.
- `register_look(spec, look, surface, race)`: register the look's material for that surface, and a wall's `trim` and `cap`, as `apply_tag_materials` does, without pointing a room at them; the names it registered.

They are in the module a build loads, so they are held to it: `apply_tag_materials` and `looks_for` may be written on them only if the corpus stays the same, and a test holds that the names, colours and words `register_look` gives a look not picked equal those a zone that picked it carries.

### How the brief names them

In [`generators/textures/brief.py`](../../../../../generators/textures/brief.py) (task 3), a function `widen(specs)` runs before the tile sizes are set: for each spec it registers every choice (`choices_for`, `register_look`) and the doorway frame, and returns the names that no spec held before it ran. `collect` takes those names and marks each entry.

- **`slots[].drawn`**, a new last key of every entry: `true` where a sampled plan drew the material, `false` where it is named because a role the plans asked for can pick it, or because it is the theme's doorway frame. An art tool that wants every look reads them all; one that wants only what the sample showed filters on it. A new field does not raise the format number.
- An entry that was not drawn has every other field, the layout picture, the template and the structure file, made the same way: they follow from the name.
- `pack.toml` gains a line for each.
- `brief.md`'s table marks them ("not drawn in these plans").
- [`scripts/texture_brief.py`](../../../../../scripts/texture_brief.py) calls `widen` between drawing the plans and `collect`.

**The tomb brief** has 14 slots today and would have 15: `craft_ossuary_shelves_wall`, `drawn` false. Its doorway frame was drawn. `pack.toml` gains one line. Every other entry gains `"drawn": true` and changes in nothing else.

`props.json` and `brief.json` read rooms, not `spec.materials`, so widening the specs does not move them.

### What is still missed

Said in [`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md), "What the brief doesn't promise", by task 3:

- **A role no sampled room asked for.** A room type the plans never drew asks for nothing. More seeds find more. Today the one ask by room type is the tomb's ossuary, which the tomb's 8 plans hold.
- **What a build gives a wall that was not drawn.** A build frames the doorways of a finished wall in its own masonry and lays a carved band and panel on it (`apply_door_surrounds`, `apply_wall_sets`). The brief does not make those for a look's wall no plan drew. No look of a role with more than one choice has any today: the bone walls take no frame of their own and no carved tiles. Task 2 holds that with a check on the shipped rules, so a new look that would need them is seen.
- **A frame's second picture.** A theme's `[doorways]` list has a second picture and the default's, taken only where a wall at the door draws the first. No wall tried does, so the brief names the one a frame takes.

### Not chosen

- **From the rules alone, with no plans.** It can make an entry ([above](#can-an-entry-be-made-without-a-spec)), but it can't tell which asks a theme's rooms meet, so it names looks no build of the theme draws. It would also be a second list of materials beside the drawn one, to keep in step.
- **Draw the plans again with each choice forced.** It would give the frames and carved tiles too, but costs as many draws again as the longest list of choices (four for the tomb), and needs a way to force a pick inside the code a build runs.
- **More seeds by default.** 16 found the tomb's fourth wall and both doorway frames here, by chance: the fourth bone wall first came at seed 15. A sample can always miss; a list can't.

### Not added

`brief.json` gains no field for what else the theme's file holds (flags, liquids, profile, wood, pools, the themes beside and against it). Each would be a new field and a changed fixture, and the work that follows step 8 puts intents, words and lore in the theme file and joins them to each slot: what the brief gives of the file is designed there, once. The lead may rule otherwise ([`archive.md`](archive.md)).

A table in `brief.json` of each role, its looks and its scope (so a tool sees that the four bone walls are one role, one to a District) is also left out: `drawn` is enough for the art tool to make every picture.

`--seeds` keeps its default of 8. With the roles' choices and the frame named, every miss found over 32 seeds is covered at 8.

## No build changes

- **Nothing in a build reads the brief.** `generators.theme_brief` and `generators.textures.brief` are in the `app` part, each recorded as "the build never calls it" ([`scripts/parts.toml`](../../../../../scripts/parts.toml), lines 362 and 364). They are imported by [`scripts/texture_brief.py`](../../../../../scripts/texture_brief.py) and by three test files, and by nothing else. [`scripts/equiv.py`](../../../../../scripts/equiv.py) writes no brief, and no file under `tests/fixtures/equiv/` or `tests/fixtures/material_snapshot.json` comes from one.
- **Task 2 edits a module a build loads,** `generators/materials.py`. It adds two functions a build does not call. If it rewrites `apply_tag_materials` or `looks_for` on them, the corpus is the judge.
- Every commit is a `Move:`. The fast corpus runs before each, with no re-record.
- **Task 3 changes the brief's fixture and is still a `Move:`.** [`scripts/check_commits.py`](../../../../../scripts/check_commits.py) asks for `Behaviour:` only where a commit changes a file under `tests/fixtures/equiv/`, and refuses a `Move:` only where it changes one of the four checkers. Task 3 does neither, so the check asks nothing of it. It changes no build, so by [`AGENTS.md`](../../../../../AGENTS.md)'s two kinds it is a `Move:`, as the commits that added the brief's layouts, structure and fidelity fields and changed this same fixture were (`90b7b45`, `4a0fccc`, `3d42a0d`, `5f839e6`). Its body says which entries the fixture gained and why.

**The texture sheet rule is not triggered.** No new kind of texture part is added: every entry named falls in a slot the sheet has ([`tests/test_texture_sheet.py`](../../../../../tests/test_texture_sheet.py)).

### The part map

`generators.textures.brief` (`app`) will import `generators.materials` and `generators.transitions` (both `generators`); `app` may import every part. If `python scripts/check_parts.py` asks for a recorded line all the same, the task stops: `scripts/parts.toml` is [step 485](../S-485-theme-checks/requirements.md#held-files)'s until it closes.

## The phase's "Done when"

This step's close is the phase's. The plan's line, each part as the Close card runs it:

| The plan says | Run at the close |
|---|---|
| `python scripts/equiv.py check` passes with no re-record over the whole phase | a fresh full corpus check on master; and every commit since the phase began (`a82cd9d`, the commit that opened step 469) that changes `tests/fixtures/equiv/` is listed, and each is a `Behaviour:` of other work (steps 482 and the like), none of a phase 4d slice |
| `python scripts/check_commits.py` is clean over its range | over `a82cd9d..master` |
| the "add one theme" test passes with no mark | [`tests/test_add_theme.py`](../../../../../tests/test_add_theme.py) passes, and holds no `xfail` |
| `python scripts/check_parts.py` finds no theme name under `generators/` | as [step 485](../S-485-theme-checks/design.md#the-phases-done-when) reads it: the check exits 0 and every recorded line is another thing's name |
| the mesh comparison test passes | [`tests/test_pack_sheet_build.py`](../../../../../tests/test_pack_sheet_build.py) |
| the brief fixture is unchanged between step 1 and step 8 | task 1's commit edits nothing under `tests/fixtures/brief/` and the fixture test passes on it; every commit since step 1 that changed the fixture is listed with its reason |

**After the close.** The phase's held files are let go. Phase 5 picks up at its step 5, which the plan held back until this phase ended because it edits `generators/semantics.py`. The held-files sentence of [`AGENTS.md`](../../../../../AGENTS.md) loses "paused between its steps 4 and 5 for phase 4d" and the sentence about phase 4d's steps, and reads: held now, by phase 5, at its step 5: `generators/geometry.py`, `generators/room_layouts.py`, `generators/room_features.py`, `generators/mesh/` (with `generators/mesh/passage/`), `generators/shapes/`; and what phase 5 step 5's slice adds when the lead opens it.

The plan adds four steps after step 8 (the builders and history proposal's first four). They join this phase in its order, change no build, and are not part of its "Done when". The lead opens them, or phase 5 step 5, by priority; this close does not open either.

## Where the plan and the code differ

1. **The brief already gets the files' values,** by way of `semantics`. The step changes where four lines read from, not what they read.
2. **Half the brief needs no change:** `slots.json` reads the theme's surface rows through the recipe book since step 3.
3. **"The fixture from step 1 must come out the same"** can't be held as written: seven commits changed the fixture on purpose between steps 472 and 482. It is held as "unchanged by the read" ([above](#the-proof)).
4. **"With no new test"** holds for the read. The fixture covers one theme and one kind of hold, so a scratch check over all 12 themes is added to the task, and no test.
5. **The step also names looks no plan drew,** which the plan does not ask for. It came from the art tool's use of the brief, and changes the fixture after the read is proved.
6. **The light is not read from the theme file:** it is not in one.

## Risks

1. **The fixture is shared with the art session** ([step 482](../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)). Task 3 waits for its colour commit, merges master before it writes the fixture, and writes it from its own tree. If the bone walls' layouts change later, that work writes the fixture again; the entries task 3 adds are then written again with the rest.
2. **A role's choices can depend on the room.** `Role.choices` takes the room's facts; `choices_for` passes the same facts `looks_for` does, so a `by` row that holds for one room is not given to another.
3. **A District-scoped role in a zone of one District** picks once; the brief still names all its choices, since another seed picks another.
4. **`widen` writes into the specs.** `props.json` and `brief.json` read rooms only. If a later reader of the specs counts materials, it must be given them before `widen` runs.
5. **The doorway frame of a theme that never frames a door.** A room that keeps a door does not always get a frame: the pair's weights must draw one too. If a theme's plans hold door rooms and still frame none at any seed, the brief would name a frame no build draws. Task 3 measures it: each frame a brief names and did not draw is drawn by some seed of 32, or the lead is told.
6. **The slow fixture test is not in the quick tier.** Each task that can move the brief runs it by name.

## Running the tasks

One step branch, `agent/s486`, which the lead makes from master. Tasks 1 and 2 share no file and neither depends on the other, so they can be worked side by side in two worktrees and brought onto the step branch in order. Task 3 follows both, on the step branch, after the art session's colour commit is on master and master is merged in. The lead merges the step branch into master once, and the batch runs the gate and full tiers. The scratch folder is `F:\Dev Projects\eq_s3d-scratch\s486\`; the task that uses it deletes it.
