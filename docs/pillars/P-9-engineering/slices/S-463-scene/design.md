# Design — S-463 The scene at the build's edge

[The plan](../../../../REARCHITECTURE.md#the-scene) says what a scene holds. This file says where it goes and what the code of 2026-12-21 (`aa814a6b`) asks of it.

## Where the code goes

| New module | Part | Reads | Holds |
|---|---|---|---|
| `scene/` | `scene` | nothing of ours | the data classes, `save` and `load` |
| `generators/to_scene.py` | `generators` | `scene` | the converter from what `ZoneBuilder.build` holds before packing. It reads the `TerFile` it is handed and imports no `core` module |
| `exporters/eq/` | `exporters.eq` | `scene`, `core` | scene to archive entries |
| `exporters/gltf/` | `exporters.gltf` | `scene` | scene to `.glb`, and the browser preview |

`scene` and `exporters` are new folders. The commit that makes one adds it to `folders` in `scripts/parts.toml` and to `PY_DIRS` in `scripts/build_pages.py`, or the page breaks.

## What the archive needs back

Found by reading `ZoneBuilder.build`, `_build_zon`, `TerFile.to_bytes` and `EqgZone.build_archive`. Each is a way to lose a byte.

- **Strings are written in the order first met:** material name, shader, then each property. The material list, its order and each property's order are kept whole in `extras["eq"]`.
- **Two TER versions.** Version 3 (a mesh with a blend) also writes the colour and the second UV; version 2 does not. The version is a hint.
- **Positions stay 64-bit until the exporter.** It narrows with NumPy where today's writer packs each float; both round to nearest, and the corpus proves it.
- **Material indices and flags are written as they are,** so a triangle with material -1 keeps it.
- **The ZON's model list mixes case:** the terrain is upper case, ladders are `NAME.MOD`, the rest lower case. Families come in one order: terrain, trees, Sites, Props, ladders. Object names carry each family's own count.
- **Door models are packed and not placed,** so a model may have no instance.
- **Lights keep their order and names,** and a volume's name carries its kind's prefix, which the exporter adds.
- **Textures cross as pixels.** Every DDS a build writes, stock Props' too, goes through `rgba_to_dds`: uncompressed, no mipmaps. A flip loop also writes a `.txt` list of its frames.
- **Which entry comes first in the archive** follows from the names' CRCs, so it isn't the scene's business.

## How the gate moves

The gate reads the archive in `_traversal_report`, `_room_gate`, `_report_without_props`, `validate`, `outdoor_dungeon_report` and `bowl_report`; the maps read it in `site_marks`, `prop_marks` and `_write_map_artifacts`. After task 6 they take the scene, its positions narrowed to 32 bits. A file on disk is still judged by loading its archive into a scene first, for scripts and tests that only have the file.

`scripts/equiv.py` calls `_traversal_report(result.eqg_path, ...)` itself, and a `Move:` commit may not edit it. So task 6 first lands a commit of its own that makes `equiv.py` hand over the build result; the corpus must pass with no re-record before the move starts.

## Order

1, 2 and 3 in turn; then 4 and 6 side by side; 5 only after phase 4 has merged, since both edit `server/app.py` and `web/src`; 7 deletes what nothing reads. Expected merges: 7, one per working task. At 14 the phase stops and reports.
