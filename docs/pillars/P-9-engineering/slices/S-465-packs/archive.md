# Archive — S-465 Props from asset packs

## What landed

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

## Notes
- **A saved zone with stock Props** (task 4) still opens and exports from its files: its `.eqg`, preview and sidecar are as written, and `export_build` packs its stock models (checked on a pre-switch build). Its room view and any rebuild draw the packs' Props, placed afresh from its seeds, not the stock ones its `.eqg` holds.
- **No fixture-pack Prop cuts floor** in the cut-floor spec (no room decor seed of 0-39 for any of its rooms), so `test_decor_cut_drop` and `test_room_tools` say the cut to the check, as the wall and stacked cases already did. The unmovable stacked case moved to the dense city at seed 17.
- **Two stock-survey tests are skipped for task 5**: the P12 stock bands (the fixture pack fills every recipe line: dungeon furniture 0.19 against 0.09-0.15, city light 0.47 against 0.24-0.44) and the read-back through the survey (a fixture web low on a wall reads with no floor under its origin).
