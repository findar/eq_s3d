# P-3 Usable in RoF2 and EQEmu — design (living)

Terms in capitals are defined in the [glossary](../../ARCHITECTURE.md#glossary).

This was checked against the code at master `c282884` (2026-12-21, after re-architecture phase 4). The format's traps
(the filename CRC, multi-chunk names, ZON radians, the footer timestamp) are in
[lessons-learned "File formats"](../../LESSONS.md#file-formats).

## The archive a build writes

Every build is named by its **Build_Name**: the zone id `gen_<ts>_<hex>`, or the CLI name. It may
hold only lowercase letters, digits and `_`, and is checked before anything is written.

A build is first a neutral scene ([`generators/to_scene.py`](../../../generators/to_scene.py) makes it). The EverQuest
exporter, [`exporters/eq`](../../../exporters/eq/__init__.py), writes that scene as `<name>.eqg`, a PFS archive holding:

| Entry | From |
|---|---|
| `ter_<name>.ter` | the TER: the whole mesh, per-triangle collision flags and materials (file format in `core/ter.py`) |
| `<name>.zon` | the ZON: the model reference `TER_<NAME>.TER`, objects (trees, Structures, Props, ladders), lights and regions (`core/zon.py`; rotations in radians, yaw first) |
| `ter_<name>.lit`, `<object name>.lit` | a dungeon's stored light: one colour for each corner of the terrain and of each placed object ([`exporters/eq/light.py`](../../../exporters/eq/light.py)) |
| `*.dds` | textures: one per material, plus model textures |
| `veg_*.mod`, `site_*.mod`, Prop and door `.mod` models | generated trees and Structures; Props from the asset packs ([step 465](../P-9-engineering/slices/S-465-packs/tasks.md)), each a model with its pack's textures; our own door models |

[`core/pfs.py`](../../../core/pfs.py) computes EQ's own filename CRC (big-endian, polynomial `0x04C11DB7`, over the name with its closing null byte)
and writes the time in the footer, so two writes differ only in their last 4 bytes.

The client works out no light for a wall: it reads one colour for each corner from the `.lit`
beside the mesh, and a mesh with none is an even, nearly black grey. So a dungeon's file stores
the light the page shows: the sum of the indoor sky, every lamp and the glow of every lava pool
at each corner, with no limit on how many lamps reach it. Its lamps are written where the client
puts them, a quarter turn from the mesh, and light only what moves (`LIT_` names). A city's and an
outdoor zone's file has no stored light yet ([P-3-36](OPEN.md#p-3-36)); its lamps are live
(`LIB_` names). How the client lights a zone was read from the client itself:
[step 504's design](../P-5-look-and-feel/slices/S-504-dungeon-light/design.md#how-the-client-lights-a-zone).

`main.py generate --gltf` also writes the scene for a game engine, through the glTF exporter
([`exporters/gltf`](../../../exporters/gltf/__init__.py)); that file is not for the EverQuest client.

## The format gate

[`analyzer/rof2check.py`](../../../analyzer/rof2check.py) `check_eqg` runs on every build attempt. It never raises: a fault becomes
a failed check that names its cause, and the checks that depend on it are marked skipped. The checks are
`pfs_reads`, `required_files`, `ter_roundtrip`, `zon_roundtrip`, `zon_model_ref`,
`material_indices`, `diffuse_textures`, `collision_policy`, `safe_point`, `bounds_sane`,
`name_consistent`. The report rides in the sidecar as `format`. A ZON or TER version, or a DDS pixel format, that no stock RoF2 file uses fails its check (`STOCK_VERSIONS`, [step 462](../P-9-engineering/slices/S-462-client-proof/archive.md)).

## Export

[`generators/export.py`](../../../generators/export.py), `POST /api/export`, `main.py export --shortname <short>`:

1. The short name must be in the Known_Zone_List ([`analyzer/data/rof2_zones.json`](../../../analyzer/data/rof2_zones.json): 496 zone short
   names from a RoF2 install, with long names from the client's zone table. The run-time scan of
   `EQ_PATH` only marks `in_install`.) The default is `arena`.
2. Rename, never rebuild: `<short>.eqg` gets `ter_<short>.ter` and its `.lit`, `<short>.zon` and the model
   reference `TER_<SHORT>.TER`, and every other entry is copied byte for byte. The maps and sidecar are renamed too.
3. The renamed archive goes through the format gate, which expects the short name.
4. Only if it passes: `<short>.sql` and `INSTALL.txt`, and on request a `<short>.bundle.zip`.

Everything lands in `<build dir>/export/<short>/`. The build's own files are only read.

An old build that holds EverQuest's models is refused. A build saved before asset packs
([step 465](../P-9-engineering/slices/S-465-packs/tasks.md)) can hold models copied from an EverQuest install: `.mod`
entries named `stock_...` in its `.eqg`. The Export copies every entry through, so `export_archive` looks first
(`stock_models`: every `.mod` whose name starts `stock_`, by `scene.types.stock_name`, the one rule the glTF export
leaves such models out by). If it finds any it raises `ExportError` before anything is written or removed. The message
names the build, says how many such models it holds and says to build the zone again. The command line prints it and
exits 1; `POST /api/export` answers 404 with it. Only models are tested, not textures. No code writes a `stock_` model
any more, and a decor rebuild can't carry one forward: it builds the zone again and takes only the terrain and the
textures from its parent ([`generators/rebuild.py`](../../../generators/rebuild.py) `saved_stages`), never a model. A
build made since asset packs holds none and exports as before. The glTF export does not refuse such a build: it leaves
those models out and counts them (`left_out`).

## The SQL

[`generators/sqlexport.py`](../../../generators/sqlexport.py) finds rows by short name (`zone.short_name`, `doors.zone`). Its columns are
pinned to EQEmu's as of 2026-11-16.

- `UPDATE zone` sets the safe point, `underworld` (100 u under the build's lowest point) and the row values of the
  build's zone type: `ztype`, `time_type`, `sky`, `castoutdoor`, `canlevitate`, the clip planes, `fog_density` and the
  five fog sets (`sqlexport.zone_row_values`). The values are stock's, measured by zone type from the PEQ database
  into [`styles/zone_row.json`](../../../styles/zone_row.json) by `scripts/zone_row_survey.py`: a flag is its group's
  most common value, and a distance, colour or density is its median. So a dungeon exported over an outdoor short name
  is indoors, with a dungeon's fog. Stock's indoor or outdoor flag is `time_type` (0 dungeon, 1 wilderness, 2 city,
  5 outdoor dungeon); `ztype` is 255 in every group, as stock keeps it ([step 47](slices/S-47-zone-row/tasks.md);
  tests per zone type from [step 84](slices/S-84-zone-row-doors/tasks.md) and
  [step 305](slices/S-305-zone-row-sky/tasks.md)). A cave takes the dungeon's row ([P-3-22](OPEN.md#p-3-22)).
- `DELETE`, then `INSERT`, the target's `doors`: one door per Gate, standing across the doorway of
  its corridor nearest the lock and centred on the opening the mesh cuts ([step 264](slices/S-264-door-rows/tasks.md)).
  `lockpick` is 32767 (unpickable), and key items are placeholders, `990000 + tier`.
- Door models: since [step 423](slices/S-423-own-door-model/tasks.md), every door is our own model, a board leaf with
  battens (`generators/door_model.py`, 52 triangles, the theme's wood, no client art). There is one model per doorway shape
  (`OBJ_EQSDOOR_<n>`, where n is its height over width in hundredths), packed in the zone's `.eqg` and not listed in the ZON,
  as stock does. A row's name is its `.mod` file's upper-cased stem. A doorway more than 1.5 times as wide as tall gets two
  leaves. A running zone loads doors only at boot or on `#reload doors`.
- The older stock-door picker is unused now ([P-3-34](OPEN.md#p-3-34)). Before step 423, doors were stock models such as `OBJ_BBDOOR1`, packed into builds with Gates. The picker took each door from a catalogue of the stock door models by theme
  ([step 55](slices/S-55-door-models/tasks.md)), choosing the one least stretched from its own shape
  ([step 105](slices/S-105-door-fit/tasks.md)). It never scaled a door model
  past 4 times its own size, let a theme with no wide enough door borrow another theme's, and left a doorway no stock
  door fits open ([step 171](slices/S-171-door-width/tasks.md)). Each theme's wide doors came from a hand-picked `[wide]` list in
  `rules/doors/themes.toml`, and a theme with none tried its `kin` first
  ([step 173](slices/S-173-theme-doors/tasks.md)). A theme marked `open` (mine_delve, whose stock mines hold no wide door)
  left such a doorway open instead of borrowing ([step 307](slices/S-307-mine-door/tasks.md)).
- Every point is in the server's frame: its x is the mesh's y and its y is the mesh's x, and a door's heading is
  mirrored, `(512 - h) % 512` (`sqlexport.to_server`, [step 420](slices/S-420-server-axes/tasks.md)).
- With `clear_spawns`, the script also deletes that zone's `spawn2`, `grid`, `grid_entries` and `ground_spawns` rows, so stock
  NPCs don't stand inside the new geometry.
- It never inserts a `zone` row. The script is text for you to review; the tool never runs it.

## What the tool does not produce

- EQEmu server-side files: `maps/base/<short>.map`, water maps (`.wtr`) and navmeshes (`nav/`).
  Without them, the server has no pathing and no water in the zone.
- `.s3d` or WLD output: we read the Classic to PoP format but write only `.eqg`.
- Spawns, loot, factions and zone lines.

Climbs and slick floors ([step 341](slices/S-341-climb-and-slick/design.md)): stock marks a ladder by its model alone
(`.s3d` `LADDERCALLBACK` actors, `OBJ_LADDER` models in `.eqg`; no polygon flag, shader or region), and our ladders
already carry that model. A slick floor is a region, never the surface (`.s3d` `DRN__` with `_S_`, `.eqg` `ASL`), and covers 0 to 12 % of an
icy zone's floor. Builds write none yet ([P-3-27](OPEN.md#p-3-27)).
