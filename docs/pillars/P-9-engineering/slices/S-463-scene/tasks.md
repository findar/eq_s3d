# Tasks — S-463 The scene at the build's edge (roadmap step 463)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-463-scene/<n>`. A `Type: human` task waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The scene, saved and loaded
  - Card: [cards/01-scene.md](cards/01-scene.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scene/`, `tests/test_scene.py`, `scripts/parts.toml`, `scripts/build_pages.py`, `mypy.ini`

- [x] 2. A build to a scene and back to its archive
  - Card: [cards/02-round-trip.md](cards/02-round-trip.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/to_scene.py`, `exporters/eq/`, `scripts/scene_check.py`, `tests/test_scene_eq.py`, `scripts/parts.toml`, `scripts/build_pages.py`

- [x] 3. The build writes through the exporter
  - Card: [cards/03-exporter.md](cards/03-exporter.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/builder.py`, `exporters/`, `scripts/parts.toml`, `scripts/scene_check.py`, `tests/test_scene_eq.py`, and one line each in `server/app.py` (`SOURCE_DIRS`), `generators/rule_schema.py` (`_CODE_PACKAGES`), `scripts/design_metrics.py`

- [ ] 4. The glTF export
  - Card: [cards/04-gltf.md](cards/04-gltf.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `exporters/gltf/`, `tests/test_gltf_export.py`, `main.py`

- [ ] 5. The preview and the sidecar move onto the scene
  - Card: [cards/05-preview.md](cards/05-preview.md)
  - Type: agent · Size: M · Depends: 4, 6
  - Owns: `core/eqg.py`, `exporters/gltf/`, `generators/builder.py`, `web/src/`, `tests/test_glb_textures.py`, `tests/fixtures/equiv/`

- [x] 6. The walk gate and the maps read the scene
  - Card: [cards/06-gate.md](cards/06-gate.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `analyzer/traverse.py`, `generators/pipeline.py`, `generators/eqmap.py`, `generators/outdoor_dungeon.py`, `generators/wilderness/build.py`, `scripts/equiv.py`, `scripts/parts.toml`

- [ ] 7. Delete the old paths
  - Card: [cards/07-delete.md](cards/07-delete.md)
  - Type: agent · Size: S · Depends: 5, 6
  - Owns: `core/eqg.py`, `generators/builder.py`, `generators/pipeline.py`, `scripts/parts.toml`, `tests/test_properties_core.py`, `tests/test_wilderness_water.py`

- [ ] 8. Look: an exported dungeon in Godot
  - Card: [cards/08-godot-look.md](cards/08-godot-look.md)
  - Type: human · Size: S · Depends: 4
  - Owns: —

- [ ] 9. A fresh session checks the phase
  - Card: [cards/09-phase-check.md](cards/09-phase-check.md)
  - Type: agent · Size: S · Depends: 7
  - Owns: this slice's `archive.md`

- [ ] 10. Close
  - Card: [cards/10-close.md](cards/10-close.md)
  - Type: agent · Size: S · Depends: 8, 9
  - Owns: ROADMAP.md, OPEN.md, AGENTS.md ("The re-architecture"), docs/pillars/P-9-engineering/, this slice
  - Where: MAIN checkout
