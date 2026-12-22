# Archive — S-465 Props from asset packs

## What landed

| Task | What | Commits |
|---|---|---|
| 1 | The pack format (`pack.toml`, glTF models), its loader `packs/`, `rules/packs.toml` and `scripts/check_pack.py` | merge `5d48cfcc` |
| 2 | The fixture pack: 113 CC0 models made from numbers by `scripts/make_fixture_pack.py` | merge `5d48cfcc` |
| 3 | Moves: the door's Pick leaves the stock lookup; the EQ export offers a model as a TerFile | `0c865216`, merge `caa17cca` |
| 4 | Builds take Props from packs (`EQ_S3D_PACKS`, else the fixture pack); one re-record of the 10 decorated cases | `ec6ed7f1`, merge `caa17cca` |
| 5 | The stock importer, catalogue, door lookup and their scripts and tests deleted (about 9,800 lines); the fixture cart a real cart's height | `2c6d5983`, `4d9fa325`, merge `7a00849d` |
| 6 | The fresh check: every "Done when" clause holds; two packs of one name are refused | `c82e4525`, merge `06826e4a` |
| 7 | Close: the stock-model looks dropped by D-6 | this close |

## Decisions

1. **Phase 4b is step 465.** Expected merges: 5, one for each of tasks 1 to 5; at 10 the phase stops and reports.
2. **Stock doors go in the same switch as stock Props** (task 4), so the corpus is re-recorded once.
3. **It opened with phase 3's Godot look still waiting.** All of phase 3's code has merged and its fresh check passed; what the look can turn up is in `exporters/gltf`, which this step reads but doesn't rewrite.
4. **What a pack says of a model** ([`packs/__init__.py`](../../../../../packs/__init__.py) has the format): only its `kind` is needed. Its own if it says so, else its kind's from [`rules/packs.toml`](../../../../../rules/packs.toml): `mount`, `solid`. Its own, else the pack's or a plain default: `set`, `front` (which also settles the side to the wall: the one across from it), `condition`, `looks` (stock's `observed.zones`), `upside_down` (`hang`), `column`.
5. **What is measured from the mesh:** width, depth, height, `below`, `walk_in`, `collision` (from its solid share), `outline`, `column.points`, `wall_side.back`; the numbers agree with how the stock catalogue measured them.
6. **What the rules hold for a kind** (`rules/packs.toml`): its Category, a wall model's height (`over`; the rule gives the height of its middle), how deep its foot sinks (`foot`) and the least scale (`scale` p10). The mesh is loaded at its real size, so the usual scale is 1.
7. **What is gone:** `era`, `suits` (nothing read it), `use` (being in the manifest is yes), `confidence`, `why`, `reviewed` and `note`, stock's counts (`placed`: each model of a kind is as likely as the next), `observed.wall` and `wall_side.standoff` (a pack's model hangs with its back on the wall), `archive`, `wld` and `textures`. `animation` is always static: a skinned or animated file is refused.
8. **`open_ground` is `indoors = true` in the manifest**, and `scripts/check_pack.py` refuses a pack whose floor model would trap a player and doesn't say so. It calls `prop_catalogue.open_ground`, so task 5 moves that function before it deletes the script.
9. **`packs` hands out its own `PackModel`, not the decor catalogue's `Model`** (it may import only `model` and `scene`). `as_decor` in `tests/test_packs.py` turns one into the other, and placement runs on it unchanged; task 4 can lift it into `generators/decor`.
10. **The fixture pack is `packs/fixture/`**, written by `scripts/make_fixture_pack.py` and checked against it by a test. Its Sets are `neutral` (every kind and Mount the recipes ask for) and `goblin`; a kind's floor model also fills `raised`, as `MOUNTS_FILLING` has it.
11. **`Pick` and `HALF_TURN` live in `generators/door_model.py`** (task 3); `doors.py` re-exports them until task 5. `exporters.eq.model_ter` is how a build packs a scene model as a `TerFile` and its textures' files.
12. **How a build finds its packs** (task 4): the fixture pack (`packs/fixture/`) by default. The setting `EQ_S3D_PACKS` (the environment or `.env`, read by `core.env`) replaces it: folders split on the path separator, each a pack (it holds `pack.toml`) or a folder of packs, so an owner's own packs can sit in a local folder that is not committed. A setting that names no pack is an error, and two packs of one name are refused. The corpus pins it blank, with `EQ_PATH`.
13. **The packs' shelf is `builder.shelf()`** (task 4), in the app part, so no new part line was needed: one `Shelf` per list of folders, its `catalogue` (`catalogue.of_packs`, each model by `catalogue.from_pack`) and `get(key)`, each model packed by `exporters.eq.model_ter`. A key no pack holds raises `builder.NotInPacks`.
14. **A pack model's looks are its manifest's own** (`observed.looks`, read by `decor.looks.model_looks`); a stock model's still come from `tags.toml` until task 5.
15. **The glTF export leaves out only stock art**: a `prop` model named `stock_*`. A pack's Prop is exported with its picture and collision, and `left_out` reads 0 for a new build.
16. **Doors did not change in the switch**: builds already pack the generated door (step 423), and nothing calls the stock `doors.doors_for`; task 5 deletes it.
17. **`rules/decor/sets.toml` names only the packs' Sets** (goblin's race); every other race, theme and zone type takes neutral. The stock cultures' file is `tests/fixtures/sets_cultures.toml`, which the Set rule tests load.
18. **The stock import is gone** (task 5). The Tag vocabulary (`KINDS`, `SETS`) lives in `generators/decor/catalogue.py`; `catalogue.shipped()` is the fixture pack's catalogue, which placement takes when given none. Placement tests that name a stock shape read it from `tests/fixtures/stock_models.json` (60 entries of the old catalogue).
19. **`rules/doors/catalogue.json` and `themes.toml`'s `[themes]` and `[wide]` stay**, read by no build: the rule editor's doors template (`rules/_templates/doors.toml`, outside the task) still names them. They go when that template does.
20. **The fixture pack's cart is a real cart's height** (5.5 u, task 5): at 3.3 u its solid top sat where a player could step, and the Site step rule refused it at every farmstead. The rule stays; only `wilderness_medium`'s corpus record changed.

## Follow-ups
- A pack owner gets wrong or unclear answers: `check_pack` refuses a solid box turned 45 degrees as a trap, a bad pack ends `main.py generate` with a traceback, and a missing `EQ_S3D_PACKS` folder is dropped without a word (task 6). Filed as [P-9-90](../../OPEN.md#p-9-90).

## Notes
- **A saved zone with stock Props** (task 4) still opens and exports from its files: its `.eqg`, preview and sidecar are as written, and `export_build` packs its stock models (checked on a pre-switch build). Its room view and any rebuild draw the packs' Props, placed afresh from its seeds, not the stock ones its `.eqg` holds.
- **No fixture-pack Prop cuts floor** in the cut-floor spec (no room decor seed of 0-39 for any of its rooms), so `test_decor_cut_drop` and `test_room_tools` say the cut to the check, as the wall and stacked cases already did. The unmovable stacked case moved to the dense city at seed 17.
- **Two stock-survey tests are skipped for task 5**: the P12 stock bands (the fixture pack fills every recipe line: dungeon furniture 0.19 against 0.09-0.15, city light 0.47 against 0.24-0.44) and the read-back through the survey (a fixture web low on a wall reads with no floor under its origin).
- **Looks dropped by D-6 at the close**, each judging stock models that builds no longer use: step 55's door models (55.1 to 55.3, S-55 task 4), step 105's door fit (105.1, 105.2, S-105 task 3), step 84's fortress doors (84.2; 84.1, the sky and fog, still waits) and step 349's fortress chests (349.2, S-349 task 3). Step 349.3 and the other decor looks judge where Props stand and stay.
- **The stale Decor words** the check found (`main.py generate --help`, `scripts/stage_timings.py` and its `--eq-path`) were fixed at the close.
- **The batch at the close** (master `107f94b2`): gate 887 passed, 10 xfailed (EQ_PATH set); full 8191 passed, 33 skipped, 19 xfailed, 1 failed, the known `test_y7` timing test, which passes alone. A push run after it failed on `eb98bc84` (a pack's converter with no part and a type finding), fixed in the close's merge.

### Phase 4b check

Task 6, a fresh session over `rearch-phase-4b-start..master` at `107f94b2`, every command run again (EQ_PATH unset unless the row says so; builds and packs under the scratch folder).

| Clause | Command | Result |
|---|---|---|
| The pack check passes the fixture pack, fails it without a licence | `python scripts/check_pack.py packs/fixture`; the same on a copy with its `licence` line removed | good, exit 0 (113 models); `pack.toml: licence: missing`, exit 1 |
| No recipe line drops on the fixture pack | `python scripts/check_pack.py --recipes` | `0 recipe lines have no model`, exit 0 |
| The plan's grep finds nothing | `grep -rn "eq_path_from_env\|Importer\|NotImportable" generators server main.py` | no line, exit 1 |
| The quick tier with no install skips no decor test | the Tests workflow on `107f94b2` (GitHub); here, the quick tier over the 33 decor, site, room, door, pack and glTF test files with EQ_PATH blank, `-rs` | success; 727 passed, 2 skipped, both stock-zone surveys (`test_site_survey.py:65` guktop, `test_site_placement.py:545` stock kind counts), no decor build or placement |
| An exported dungeon's glTF holds its Props as meshes | `main.py generate --gltf` of a decorated dungeon, city, wilderness and outdoor dungeon (seeds 11-14, Decor normal), read back | format verdict passed on all four; glTF Props 43, 63, 53, 38 nodes, every one a mesh, `left_out` 0; each `.eqg` Prop's solid triangles equal its pack model's |
| The full corpus passes after its re-record | `heavy.py run -- equiv.py check --jobs 6`; again with EQ_PATH set to the install and not pinned | 47 of 47 the same, both times; no `_bare` twin left. Two `Behaviour:` commits re-recorded: `ec6ed7f1` (the switch) and `4d9fa325` (one case, decision 20) |
| The Pages smoke passes | the Pages workflow on `107f94b2` (GitHub) | success (not run here: no browser driver installed) |
| Every commit is of its kind | `python scripts/check_commits.py rearch-phase-4b-start..master` | 38 commits checked, 0 bad |
| Build time (the plan's speed guard) | `heavy.py run -- equiv.py check --fast`, one process | 38 of 38 the same; 173 s against 174 s recorded |
| The batch | the lead's gate (EQ_PATH set) and full (unset) over `107f94b2` | gate 887 passed; full 8191 passed, 1 known timing flake that passes alone |

Packs the tests don't have, written from numbers (`make_packs.py` in the scratch folder):

- **A good pack** (four models: a stool in centimetres, a barrel under a scaled node, a wall lamp facing +x, a crate as `.gltf` text under a turned node) measures right (0.40 x 0.40 x 0.45 m, 0.60 x 0.90 m, the turn baked in). Built alone and beside the fixture pack, its models are placed, packed and exported whole (21 of its barrels in a dense city).
- **Broken packs** (bad TOML, a missing file, no kind, an unknown kind, a negative, zero, text or 100-fold scale, a non-glTF file, a cut file, a path out of the folder) are each refused by name, every fault at once, by the check and by a build.
- **Two packs of one name** were refused by a build only when they shared a model name, and never by the check. Fixed in `c82e4525`, with a test that fails before it.

Found and not fixed:

- `check_pack.open_ground` refuses a plain solid box turned 45 degrees and taller than a step (0.9 m and up) as a trap: its reach dilation uses the cross structure, so a diagonal face reads 1.41 times as far. With a 3 x 3 square structure the same boxes pass. The pack's owner gets "write indoors = true" for a harmless crate, and the model leaves Sites.
- A bad pack or a clash stops `main.py generate` with a Python traceback; the last line is the clear message. Nothing in `main.py` or `server/app.py` catches `PackError`, so the page's server would answer with an error of its own.
- `EQ_S3D_PACKS` drops a folder that doesn't exist when another one holds a pack, so a typo goes unnoticed.
- Stale words: `main.py generate --help` says Decor needs EQ_PATH; `scripts/stage_timings.py` prints that Decor falls back to none without it.
- The plan's step 6 removal list keeps two files on purpose: `rules/doors/catalogue.json` (decision 19) and `scripts/decor_room.py`, now drawn from the packs.

Deleted and skipped tests, read through: nothing lost that guards today's builds, except one thing no test pins now: that a pack Prop's solid triangles read back from the `.eqg` as the pack has them (`test_room_gate_reads_imported_models` did that for stock). The corpus catches a change to those bytes, and the read-back here found none. The stock door choice, the catalogue, the importer and the stock bands guarded code that is gone. Order independence (`test_build_order`) and Props standing on the floor (`test_floor_props_stand_on_the_floor_under_them`) now run with no install.
