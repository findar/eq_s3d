# Archive — S-466 Texture sheets from packs

## What landed

| Task | What | Commits |
|---|---|---|

## Decisions

1. **A pack's texture art is `Pack.sheets`** (task 1, `packs/sheets.py`): `named`, each `[textures]` entry as a `Named` (its picture, `materials`, `frames` and `frame_ms`, `variants`; `fills` and `Sheets.for_material` give what it fills), and `picks`, a `Picks` of the nine tables (`""` read as None; every table optional, `tint` 0 when unsaid) with `pictures`, every PNG at the top of the folder by stem. Pixels are RGBA and read-only.
2. **What is checked where** (task 1): `packs.load` refuses what the pack alone shows (fields, files, a path out, an unreadable picture, a side no power of two, over `limits.texture`, a `[picks]` stem with no picture, a material filled twice); `check_pack.sheet_faults` what needs the sheet: the slot `slot_of` gives, every named picture (frames, variants) `tile_px` square, frames only in the `liquid` slot, a `none`-layout slot refused, a picked picture's sides dividing `tile_px`. The brief's `pack.toml` leaves out a `none`-layout material. `Fault` and the field reader moved to `packs/fields.py` (re-exported from `packs`), and `gltf.pixels` is a function both readers use.
3. **The pack provider** (task 2, `generators/textures/packed.py`): `packed.read` reads a pack's sheets with no model measured, and the builder holds `builder.pack_sheets()` (`pack_folders`' sheets, once per process) over the whole build through `factory.texture_packs`, so `matched_layout` lays a pack wall's tiles on the picture they are carved from. `factory.pack_found` asks first, after a forced provider and a `procedural` or `placeholder` mode (env or build; `library` keeps the pack, as the design says), and before the carve. A variant without its own picture takes the plain one; only a plain entry's picture loops. `PackProvider` is in the factory, since `packed` may not import `dds` (no new parts line). Cache keys take the pack, folder, file and a pixel digest.
4. **The sidecar names a `pack` material's `pack` and `pack_file`** (task 2); a carved tile names its wall's, a blend its first texture's. The builder asks the pack by the material's own name before `paint_name`, so a liquid named in a pack wins over its painted look. A spec's frieze and panel materials are still chosen (`apply_wall_sets`, in `plan_to_spec`) from the library's picture, outside any build.

5. **The Kenney library is the pack `kenney_retro_fantasy`** (task 3): its `pack.toml` holds `library.py`'s nine stem tables as `[picks]`, and `library.py` reads them at import into the same names (`THEMES`, `COVER_GROUNDS` and the rest stay importable; `LIBRARY_DIR` is gone, `library_png` gives the sidecar's path). No code names the unmoved folder: `textures.packed.library_pack` takes the one pack in `assets/textures/` whose manifest has `[picks]`. `rules/packs.toml` was tried first, but it is a rule-editor file (a `[library]` table needs its template, `rules/_templates/packs.toml`, and a path the sidecar hashes is no rule to tune on the page). `LibraryProvider` draws it in any process, not through `texture_packs`, since plans, specs and `transitions` pick its pictures outside a build.
6. **`covered.ground_of` compares a pick with `"wall_rock"`** (task 3), a picture of this pack: a library pack that names its rock otherwise changes which floors drop rubble. The code is left as it was.

## Follow-ups

## Notes
