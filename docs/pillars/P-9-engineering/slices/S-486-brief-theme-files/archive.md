# Archive — S-486 The brief reads the theme files

## What landed

| Task | Commit | What |
|---|---|---|
| 1 | `113d2e08` | [`generators/theme_brief.py`](../../../../../generators/theme_brief.py): `colours` takes a theme's colours, words and where they hold from its file through `ai.themes.themes()`, every role the file lists; the fade and the light still come from `generators/semantics.py`. It edits nothing under `tests/fixtures/brief/` |
| 2 | `1dbb199e` | [`generators/materials.py`](../../../../../generators/materials.py): `choices_for` (every look a room's asked-for role could pick) and `register_look` (a look registered as a build that picked it does, pointing no room at it); no build calls either |
| 3 | `7badde56` | [`generators/textures/brief.py`](../../../../../generators/textures/brief.py): `widen` names the looks not picked and the theme's doorway frame, and every entry of `slots.json` ends with `drawn`; the tomb fixture gains the shelved bone wall (15 slots), its other entries gain `"drawn": true` and change in nothing else |
| 4 | this close | Trackers; P-9's `DESIGN.md` says how the brief reads the theme files and what it names; the phase's "Done when", below; the held-files line of `AGENTS.md` and the plan's note |

One merge, `a5e0e6a9`: `python scripts/check_commits.py a5e0e6a9^1..a5e0e6a9` checks 9 commits and finds none bad, and none of them changes a file under `tests/fixtures/equiv/`. No build changed. The lead's batch over master `54aec35e` (2026-12-24): fast corpus 38 of 38 the same; gate 889 passed, 10 expected failures; full 8555 passed and 1 failed, the texture timing test of [P-9-46](../../OPEN.md#p-9-46) (2.22 s of CPU time added against its 2 s budget under load; alone under the lock at this close, `python -m pytest tests/test_texture_conformance.py -q -n 0 -k y7`: 1 passed). That test has failed in 6 of the last 7 batch full runs and is an open item again. Run at the close: `python scripts/heavy.py run -- python -m pytest tests/test_theme_brief.py tests/test_tag_materials.py tests/test_texture_sheet.py -q -n 0`: 30 passed; `git grep -n "PURPOSE_PALETTES\|_THEME_PALETTES" generators/theme_brief.py` finds nothing; the tomb brief written to a scratch folder has 15 slots and names the four bone walls, `craft_ossuary_shelves_wall` alone with `drawn` false.

### The phase's "Done when"

Phase 4d's line, each part run on master `54aec35e` at this close by a session that took no earlier report as proof:

1. **The corpus, with no re-record over the whole phase.** `python scripts/heavy.py run -- python scripts/equiv.py check`: 47 of 47 cases the same. `git log --format="%h %s" a82cd9d..master -- tests/fixtures/equiv/` lists 16 commits. Twelve are `Behaviour:` commits of other work, none with a trailer of a phase 4d slice (S-469, S-472 to S-481, S-484 to S-486):

   | Commit | Whose |
   |---|---|
   | `688784bc`, `8aca431f` | S-482 task 2: the tomb ceiling's slabs, then their colour |
   | `45f9b75f`, `deff8024` | S-459 tasks 11 and 10: a mine's dug galleries, and their bends |
   | `025cb39f` | a small change with no slice: the fortress floor is worn flagstone (a theme row's values; `Serves: Priority 0; G-5`, no `Task:`) |
   | `3fb12851` | a small change with no slice: a carved panel's sides break the joints |
   | `b2a17669` | a re-record of the builds two merged fixes both changed (steps 401 and 455) |
   | `b8726d0b`, `51bd7ea1` | S-455 tasks 10 and 9: the fortress walked round, the tomb's way down |
   | `f632f76f` | S-378 task 5: Map labels |
   | `21c5f7da` | S-406 task 6: a race's roof at its doors |
   | `4d790616` | S-401 task 5: a second hall under a great hall |

   The other four are merges (`29504e66`, `721fe77e`, `a29c846f`, `1d614759`), listed because each joins two sides that changed different corpus files: in each, every corpus file is one parent's or the other's, byte for byte, and none holds content of its own. `025cb39f` changed a shipped theme's row on purpose: it is content, a `Behaviour:`, and no step of this phase.
2. **The commit check over the phase's range.** `python scripts/check_commits.py a82cd9d..master`: 416 commits checked, 0 bad. `a82cd9d` is the commit that opened step 469, the phase's first, and carries the tag `rearch-phase-4d-start`.
3. **The "add one theme" test passes with no mark.** `python scripts/heavy.py run -- python -m pytest tests/test_add_theme.py -q -n 0`: 1 passed; `git grep -n "xfail" tests/test_add_theme.py` finds nothing.
4. **No theme name under `generators/`.** `python scripts/check_parts.py` exits 0: 12 theme names looked for, 6 recorded names (10 constants), 3 of them (7 constants) under `generators/`. `--list` gives each with what it is: `cave` in `generators.layout` (3) and `analyzer.style_builder` (1), a style profile's name; `warren` in `generators.semantics` (3), a room type's name; `cave` in `generators.textures.factory` (1), a word looked for in a material's description; `tomb` and `temple` in `ai.edits` (1 each), words a person types for a room type. None is a theme compared by name ([step 485](../S-485-theme-checks/archive.md)'s reading).
5. **The mesh comparison test passes.** `python scripts/heavy.py run -- python -m pytest tests/test_pack_sheet_build.py -q -n 0`: 3 passed.
6. **The brief fixture, step 1 to step 8.** `git log --format="%h %s" a82cd9d..master -- tests/fixtures/brief/` lists ten commits, and task 1's (`113d2e08`) is not one: it edits `generators/theme_brief.py` and `docs/BRIEF_FORMAT.md` only. Each of the ten changed the fixture on purpose:

   | Commit | Why |
   |---|---|
   | `45625add` | S-469 task 2: the fixture is added |
   | `90b7b45e` | S-472: each material's layout picture and words |
   | `4a0fcccd` | S-473: the structure files |
   | `b81f3ca5` | S-474: structure for vaults, cobbles, irregular paving and floor boards |
   | `3d42a0da` | S-475: the stock textures' colours and detail size |
   | `3fb12851` | a `Behaviour:`: a carved panel's sides moved the tomb wall's box |
   | `8aca431f` | a `Behaviour:`, S-482: the tomb's ceiling of roof slabs |
   | `5f839e63` | S-480: structure for bone walls and two trims |
   | `688784bc` | a `Behaviour:`, S-482: the slabs' colour |
   | `7badde56` | task 3 here: `drawn`, and the shelved bone wall |

   The fixture test on `113d2e08` itself was not run again at the close (that needs a checkout of that commit); task 1's Result and commit stand for it. It passes on master: the phase's seven test files, the brief's among them (`tests/test_add_theme.py`, `test_theme_list.py`, `test_check_parts.py`, `test_theme_files.py`, `test_pack_sheet_build.py`, `test_tag_materials.py`, `test_theme_brief.py`, `-n 0` under the lock): 149 passed.
7. **Step 485 is closed**, and so is every other step's slice: S-469, S-472 to S-481, S-484 and S-485 are `done` in [P-9's `PLAN.md`](../../PLAN.md).

Also run: `python scripts/material_snapshot.py --check` prints `unchanged`.

## Decisions

1. The lead's rulings at opening (2026-12-23): `colours` gives every role a theme's file lists; `brief.json` gains nothing else from the file in this step; every look is named from what drawn rooms asked for, with each choice their roles could pick, not from the rules alone (that would name ice and lava in a tomb's brief); an entry no sampled build drew is marked `drawn: false`; a doorway frame is named where a door room was drawn, first candidate only; an undrawn wall's frame and carved tiles are not made; the two new functions are public in `generators/materials.py`; `--seeds` stays 8; task 3 is a `Move:`, as the four earlier commits that changed this fixture without changing a build were. The plan's "the fixture from step 1 comes out the same" is read as: task 1 edits nothing under `tests/fixtures/brief/` and the fixture test passes on it.
2. Task 1 (`113d2e08`): `theme_brief.colours` takes `colours` and `colours_hold` from the theme's file through `ai.themes.themes()`, found by name: every role the file lists, in the order of `ai.themes.ROLES`, and the hold as the file writes it. It still takes two things from `generators/semantics.py`: the fade (`_desaturate` at `VARIANTS` levels 1 and 2, the floor and the wall only), because that is the code a build fades a District's colours with and not a table of themes, and the light (`purpose_light`), which is in `rules/lights/districts.toml` and in no theme file. "Unchanged between step 1 and step 8" was held as: the commit edits nothing under `tests/fixtures/brief/`, the fixture test passes on it, and `brief.json` for the 12 themes and for no theme is the same bytes before and after.
3. Task 2 (`1dbb199e`), what task 3 builds on, both in `generators/materials.py`:
   - `choices_for(spec, room, rules=None) -> Dict[str, Tuple[Look, ...]]`: surface to the looks (`Look` objects, in the role's order) the role the room asks for there could pick, from the same facts `looks_for` uses. A room with a look of its own gives that look alone on both surfaces; a room that asks for nothing gives `{}`. A look is listed whether or not it has that surface. A tomb's ossuary gives `{"wall": (ossuary_hague, ossuary_cemented, skull_wall, ossuary_shelves)}`.
   - `register_look(spec, look, surface, race) -> Tuple[str, ...]`: takes a `Look`, and the room's race as `room_race(spec, room) or ""`. It registers the look's material for the surface and, for a wall, its `base` (where a texture set; `dungeon` adds nothing), `trim` and `cap`, in that order, and points no room at them. It returns only the names the zone did not hold before the call, in the order added: `()` where the look leaves the surface out or the zone held them all. For the shelved bone wall on a tomb zone that drew another bone wall it returns `("craft_ossuary_shelves_wall",)`; on a bare zone, that name, `craft_trim_sill_wall` and `craft_trim_knuckles_wall`.
   - A look not drawn gets no doorway frame and no carved band or panel for its wall: `apply_door_surrounds` and `apply_wall_sets` read a room, and `register_look` points at none. `test_no_look_of_a_role_with_a_choice_needs_a_frame_or_carved_tiles` holds that no shipped look that is one of several choices needs either.
   - `looks_for` now shares a helper (`_asked`) with `choices_for`; `apply_tag_materials` was left as it is, since it needs the base, trim and cap names one by one for the room.
4. Task 3 (`7badde56`), what the brief names and what `drawn` means:
   - **What is named beyond what was drawn** (`generators.textures.brief.widen`, run on the sampled plans before the tile sizes are set): for each room of each plan, every look the role it asks for could pick there other than the one it picked, registered by `materials.register_look`; and the theme's doorway frame (`transitions.doorway_material`, with the walls the plan's rooms and corridors take) in each plan that holds a room that keeps a door (`wants_door` on the room's type and its laid-out kind). A plan with no such room gets no frame: a cave's brief names none.
   - **The picked look is skipped** (the lead's ruling during the task). The build holds it in the form it draws; registered again, a mine's flooded room named `water_wall`, which its hewn walls draw as `water_rock_wall` and no mine build holds.
   - **`slots[].drawn`**, the last key of every entry: `true` where one of the sampled plans drew the material, `false` where none did and `widen` named it. More seeds can turn a `false` to `true` and change nothing else in the entry.
   - **What an entry not drawn has and lacks.** It has every field of a drawn one, its layout picture, its template, its `pack.toml` line and its structure file where its family has one (the shelved bone wall has none until step 487), all made by the build's own functions. It lacks what a build gives a wall from its room: a frame in the wall's own masonry and carved tiles. No look that is one of several choices takes any today (Decision 3).
   - **Measured at 8 seeds:** four entries are not drawn, each first drawn at a later seed: the tomb's `craft_ossuary_shelves_wall` (seed 15), a warren's `doorway_wall_wood_trimsheet_wall` (12), a corrupted sanctum's `doorway_floor_stone_trimsheet_wall` (12) and a temple's `doorway_floor_stone_trimsheet_wall` (38). The design expected three; the temple's frame is drawn by none of seeds 1 to 32 and by 9 of seeds 33 to 160, and the lead accepted it as a material a build draws. The other eight themes name nothing new.
   - **The tomb brief** has 15 slots (14 before): the shelved bone wall is the one added. `brief.json` and `props.json` did not change.
   - **Still missed** ([`docs/BRIEF_FORMAT.md`](../../../../BRIEF_FORMAT.md), "What the brief doesn't promise"): a role no sampled room asked for; the frame and carved tiles of a wall not drawn; a frame's second picture; a frame in a theme whose sampled plans hold no door room; the rough form of a look not picked.

## Follow-ups

## Notes

- **A look not picked is named before any wall style.** A room with hewn or rough walls draws its wall's look as `<set>_rock_wall` (`wall_styles._apply_look`). `widen` names an unpicked look as the rules name it, so in such a room it would lack the rough form. No shipped role with more than one look is asked for by such a room: the one such ask is a tomb's ossuary. No test holds this: task 3's `Owns` has no test file. A new role with several looks that a hewn room can ask for should come with one.
