# Archive — S-466 Texture sheets from packs

## What landed

| Task | What | Commits |
|---|---|---|
| 1 | `[textures]` and `[picks]` in `pack.toml`, read into `Pack.sheets`; `check_pack.py` fits them to the texture sheet; the brief writes a `pack.toml` | `2e9d74f2`, merge `1efff59d` |
| 2 | The pack provider: a material a pack names is drawn from its picture, frames and wear variants included | `ea13ce97`, merge `0a2dd2e1` |
| 3 | The Kenney library is the first pack (`Move:`, the 47 corpus cases unchanged) | `c2e9cd9e`..`6ae9a624`, merge `d6c08ede` |
| 4 | A test: a replaced wall shows in the `.eqg` and the `.glb`, nothing else changes | `a90554ee`, merge `e94b04a4` |
| 5 | The fresh check; a doorway stem is checked by the pack's names | `2d061350`, merge `8ac21802` |
| 6 | Close | this close |

## Decisions

1. **A pack's texture art is `Pack.sheets`** (task 1, `packs/sheets.py`): `named`, each `[textures]` entry as a `Named` (its picture, `materials`, `frames` and `frame_ms`, `variants`; `fills` and `Sheets.for_material` give what it fills), and `picks`, a `Picks` of the nine tables (`""` read as None; every table optional, `tint` 0 when unsaid) with `pictures`, every PNG at the top of the folder by stem. Pixels are RGBA and read-only.
2. **What is checked where** (task 1): `packs.load` refuses what the pack alone shows (fields, files, a path out, an unreadable picture, a side no power of two, over `limits.texture`, a `[picks]` stem with no picture, a material filled twice); `check_pack.sheet_faults` what needs the sheet: the slot `slot_of` gives, every named picture (frames, variants) `tile_px` square, frames only in the `liquid` slot, a `none`-layout slot refused, a picked picture's sides dividing `tile_px`. The brief's `pack.toml` leaves out a `none`-layout material. `Fault` and the field reader moved to `packs/fields.py` (re-exported from `packs`), and `gltf.pixels` is a function both readers use.
3. **The pack provider** (task 2, `generators/textures/packed.py`): `packed.read` reads a pack's sheets with no model measured, and the builder holds `builder.pack_sheets()` (`pack_folders`' sheets, once per process) over the whole build through `factory.texture_packs`, so `matched_layout` lays a pack wall's tiles on the picture they are carved from. `factory.pack_found` asks first, after a forced provider and a `procedural` or `placeholder` mode (env or build; `library` keeps the pack, as the design says), and before the carve. A variant without its own picture takes the plain one; only a plain entry's picture loops. `PackProvider` is in the factory, since `packed` may not import `dds` (no new parts line). Cache keys take the pack, folder, file and a pixel digest.
4. **The sidecar names a `pack` material's `pack` and `pack_file`** (task 2); a carved tile names its wall's, a blend its first texture's. The builder asks the pack by the material's own name before `paint_name`, so a liquid named in a pack wins over its painted look. A spec's frieze and panel materials are still chosen (`apply_wall_sets`, in `plan_to_spec`) from the library's picture, outside any build.

5. **The Kenney library is the pack `kenney_retro_fantasy`** (task 3): its `pack.toml` holds `library.py`'s nine stem tables as `[picks]`, and `library.py` reads them at import into the same names (`THEMES`, `COVER_GROUNDS` and the rest stay importable; `LIBRARY_DIR` is gone, `library_png` gives the sidecar's path). No code names the unmoved folder: `textures.packed.library_pack` takes the one pack in `assets/textures/` whose manifest has `[picks]`. `rules/packs.toml` was tried first, but it is a rule-editor file (a `[library]` table needs its template, `rules/_templates/packs.toml`, and a path the sidecar hashes is no rule to tune on the page). `LibraryProvider` draws it in any process, not through `texture_packs`, since plans, specs and `transitions` pick its pictures outside a build.
6. **`covered.ground_of` compares a pick with `"wall_rock"`** (task 3), a picture of this pack: a library pack that names its rock otherwise changes which floors drop rubble. The code is left as it was.

## Follow-ups
- A build doesn't run the sheet check: a pack `packs.load` takes but `check_pack` refuses (a 128 px wall picture) crashes a build in `matched.courses` with an `IndexError` (task 5). Added to [P-9-90](../../OPEN.md#p-9-90), a pack owner's wrong or unclear answers.

## Notes
- **The batch** over master `d6c08ede`: gate 887 passed, 10 xfailed (EQ_PATH unset); full 8252 passed, 11 skipped, 19 xfailed, 2 failed (EQ_PATH set): `test_y7_recipe_textures_add_at_most_2s`, the known timing test (alone, twice each before and after the phase: passes, about 26 s a run either way), and `test_export_grounding::test_no_door_model_is_global`, left broken by step 465 task 5 (it took a WLD reader with no actors table; only an install run reaches it), fixed in `503bf9d0` by listing the 0x14 actors itself.
- **A pack wall with no brick courses gets no frieze or panel** (task 5's whole-theme pack): `apply_wall_sets` lays them only on a wall whose picture shows courses, so a pack's own frieze and panel pictures go unused there. The rule is older than the phase.
- Wording, from the check: the unknown-field message leaves `abandoned` and `ruined` out of its list; the no-slot message reads "write a name is lower-case letters".

### Phase 4c check

Task 5, a fresh session over `rearch-phase-4c-start..master` (`d6c08ede`), 2026-12-21; scratch packs and scripts in `F:\Dev Projects\eq_s3d-scratch\s466check\`.

| Clause | Command | Result |
|---|---|---|
| Full corpus, no re-record | `python scripts/heavy.py run -- python scripts/equiv.py check` (EQ_PATH unset) | 47 of 47 the same; builds 231 s against 216 s recorded |
| No folder or stem table in textures | `grep -n "LIBRARY_DIR\|kenney" generators/textures/*.py` | nothing. Stem literals left only in `painters/liquids.py` and `painters/natural.py` (`load_png("floor_ground_water")`), there before the phase; no table |
| A wrong-size sheet fails | `python scripts/check_pack.py <pack with a 128 px temple_wall.png>` | exit 1: "temple_wall.png is 128 x 128: the surface slot's picture is 256 x 256 pixels" |
| Replaced wall in both exports | `python -m pytest tests/test_pack_sheet_build.py -q` | 2 passed (and 172 passed over `test_pack_sheet_build`, `test_pack_textures`, `test_packs`, `test_library_textures`, `test_texture_manifest`) |
| Pages smoke | GitHub Actions, Pages run 50975746986 on `d6c08ede` | success, with the step "Generate a dungeon in headless Chromium" |
| No bad commit | `python scripts/check_commits.py rearch-phase-4c-start..master` | 21 commits checked, 0 bad |
| Build time | `python scripts/heavy.py run -- python scripts/equiv.py check --fast` | 38 of 38 the same; 194 s against 174 s recorded (+11%, under the 15% guard; run straight after the batch's full suite) |
| Parts, packs | `python scripts/check_parts.py`; `check_pack.py assets/textures/kenney-retro-fantasy`, `packs/fixture` | clean; both good |
| Batch gate and full | the lead's batch | not reported to this check |

- **Old against new picks**: the old `library.py` (`git show rearch-phase-4c-start:...`) against the new one over 24,053 names (every theme key plus 15 near-misses, each race, each variant in three word orders, three surfaces, crafted, doorway for every stem and for odd ones, wild and liquid tails, covered floors) in 6 surface classes: `pick`, `kind`, `recolour_of`, `is_room_floor`, `cover_share`, `covered_parts` and 1,016 `LibraryProvider` draws are the same, as are every table, its order and value types, and `load_png` of all 117 pictures. The only difference was a doorway stem that finds its file only on a case-blind disk or through a path; fixed (`2d061350`): `transitions._doorways_file` now checks a stem by the pack's names, as `pick` and `load_png` read it, not the disk.
- **A whole theme** from `texture_brief.py --theme temple`'s `pack.toml` (7 pictures, the liquid with 2 frames, a ruined wall): `check_pack` good. Temple seed 1 built with it: every material it drew is `pack`, the `.eqg` and `.glb` pictures are the PNGs, and the water's loop is in the sidecar (3 frames, 150 ms), the `.eqg` (`liquid_holy_water.txt` and `_f01`, `_f02`) and the `.glb`'s `extras.frames` (3 frames equal to the PNGs). The pack's frieze and panel were not drawn: its wall picture (a pattern) shows no courses, so the build lays no frieze or panel at all (`apply_wall_sets`' rule for a wall with no courses), whatever pictures the pack has for them.
- **Broken packs**, 22 faults: refused with the field named by the loader (missing file, frame or variant, a path out, a corrupt picture, a side not a power of two, over the cap, filled twice, no slot, a bad name, an unknown field, `frames` with no `frame_ms`, `[picks]` stem missing, bad tint, bad surface) or by `check_pack` (wrong size, wrong slot, frames off a liquid, the `none` slot, a 512 px pick). A 16-bit grey picture is accepted.
- **A build doesn't run the sheet check.** A pack that `packs.load` takes but `check_pack` refuses reaches a build: the 128 px wall crashed it in `matched.courses` (`IndexError: index 128 is out of bounds`, from `geometry._set_walls`); a wrong `slot` builds. Not fixed here: where the slot check should live for a build is a design call.
- **Beside a pack of Props only** (`packs/fixture;packs/made_props`): every `.dds` and `.txt` in the `.eqg`, every `.glb` picture and every sidecar texture entry is the same as with no setting.
- Wording: the unknown-field message lists `slot, file, materials, frames, frame_ms` and leaves out `abandoned` and `ruined`; the no-slot message reads "write a name is lower-case letters ...".
