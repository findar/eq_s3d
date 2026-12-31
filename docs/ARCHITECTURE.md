# Architecture

How eq_s3d turns your control settings into an EverQuest zone, and where each part lives in the
code. It was last checked against master `d0e9e4b` (2026-12-21), partway through the
[re-architecture](REARCHITECTURE.md). For more depth on one part, read that pillar's `DESIGN.md`
under [`docs/pillars/`](pillars/README.md). For why things are the way they are, read its
`DECISIONS.md`. Terms in capitals (District, Socket, Draw) are defined in the
[glossary](#glossary) at the end. The rules for IDs and links are in
[`docs/STYLE.md`](STYLE.md).

## In one paragraph

You set the controls, and they make a **ZonePlan**. The expander turns the plan into a
**ZoneSpec**: every room, corridor, light, region, lock and material, as data. The builder turns
the spec into a **scene**: plain meshes, textures, models and lights, in no game's format. The
exporters write files from the scene. The `.eqg` archive the client loads holds a terrain mesh
(TER), a placement file (ZON) and textures (DDS). Beside it go a `.glb` preview for the browser
and a `.zone.json` sidecar of advisory data. The pipeline then walks the scene's mesh with a player-sized agent and
checks the archive's format. A zone that fails is thrown away and drawn again. Only a zone that
passes is moved into its version folder (`output/web/<zone>/v<n>/` from the web app) and
shown.

## The pipeline

```
 web page / CLI
      |  controls
      v
 ai/  from_controls ────────► ZonePlan  (validated, normalised)
      |  ai/expand.plan_to_spec
      v
 generators/  layout · districts · semantics · room dressing ──► ZoneSpec  (the IR)
      |
      |  pipeline.generate_validated
      |    1. quality.measure the spec; redraw a dull one (up to 32 Draws)
      |    2. ZoneBuilder.build in a scratch folder:
      |         World → Attach → Build (TER) → Decor → textures → Pack (scene → .eqg, .glb, sidecar)
      |    3. gates: analyzer.traverse.validate (walk the scene) + analyzer.rof2check (format)
      |       fail → reroll the stage to blame (decor, rooms, else a fresh seed); pinned seed → error
      |    4. pass → map outline, SVG map, EQ map files, hand-offs, saved inputs; move to v<n>/
      v
 output/web/<zone>/v<n>/   ──► rebuild / edit (v<n+1>) · export (export/<short>/) · glTF · room view
```

| Stage | Code | In | Out |
|---|---|---|---|
| Request | [`server/app.py`](../server/app.py) route `/api/generate`; [`main.py`](../main.py) command `generate` | control values, seeds | a call to the plan |
| Plan | [`ai/schema.py`](../ai/schema.py) `ZonePlan.from_controls` and `validate` | controls | `ZonePlan` |
| Expand | [`ai/expand.py`](../ai/expand.py) `plan_to_spec` | `ZonePlan`, seed, rooms seed | `ZoneSpec` |
| Layout | [`generators/layout.py`](../generators/layout.py) `LayoutGenerator`, behind [`generators/layout_engine.py`](../generators/layout_engine.py): `ClassicEngine` (TinyKeep) or `GraphEngine` (graph rewriting from [`rules/topology/`](../rules/topology)) | zone type, room count, race, theme, verticality, hall length | rooms, corridors, Levels, pacing roles, Gates |
| Districts | [`generators/districts.py`](../generators/districts.py) | the room graph | `DistrictSpec` list, Threshold corridors |
| Content | [`generators/semantics.py`](../generators/semantics.py) (room types from [`rules/rooms/purposes.toml`](../rules/rooms/purposes.toml)), [`generators/tags.py`](../generators/tags.py) (room tags, [`rules/tags/tags.toml`](../rules/tags/tags.toml)), [`generators/materials.py`](../generators/materials.py) (material roles, [`rules/materials/materials.toml`](../rules/materials/materials.toml)), [`generators/stonework.py`](../generators/stonework.py) (what a rail, a block or a step is cut from), [`generators/wall_styles.py`](../generators/wall_styles.py), [`generators/room_layouts.py`](../generators/room_layouts.py), [`generators/room_scales.py`](../generators/room_scales.py), [`generators/transitions.py`](../generators/transitions.py) | theme, race, tint, Districts | room types, palettes, lights, regions, Outlines, Features, Transitions |
| Landscape | [`generators/wilderness/`](../generators/wilderness) (Design_Matrix, synthesis, bowl), [`generators/outdoor_dungeon.py`](../generators/outdoor_dungeon.py), [`generators/envelope.py`](../generators/envelope.py) | biome, edges, seed | the `wilderness` payload on the spec; an outdoor dungeon's Envelope |
| Quality | [`generators/quality.py`](../generators/quality.py) | the spec's room graph | `QualityReport` (pass, or degraded with the metrics that fell out of band) |
| Build | [`generators/builder.py`](../generators/builder.py) `ZoneBuilder.build`; [`generators/to_scene.py`](../generators/to_scene.py) makes the scene; [`exporters/eq/`](../exporters/eq) writes the `.eqg`, [`exporters/gltf/`](../exporters/gltf) the `.glb` preview and the sidecar | the spec, stage seeds | the `Scene`, `.eqg` (TER, ZON, DDS inside), `.glb`, `.zone.json`, stage hand-offs |
| Gate | [`analyzer/traverse.py`](../analyzer/traverse.py) `validate` and [`analyzer/bowl_gate.py`](../analyzer/bowl_gate.py) on the scene; [`analyzer/rof2check.py`](../analyzer/rof2check.py) `check_eqg` on the archive | the build's scene, its `.eqg` and the spec | `TraversalReport`, `FormatReport` |
| Post-pass | [`generators/mapgeom.py`](../generators/mapgeom.py), [`generators/mapview.py`](../generators/mapview.py), [`generators/eqmap.py`](../generators/eqmap.py) | the accepted scene's mesh | `<name>.map.svg`, `maps/<name>.txt` and its layers `_1` to `_3` |
| Versions | [`generators/rebuild.py`](../generators/rebuild.py), [`generators/edits.py`](../generators/edits.py), [`generators/resize.py`](../generators/resize.py), [`ai/edits.py`](../ai/edits.py) | a version's saved spec and stages | the next version `v<n+1>` |
| Export | [`generators/export.py`](../generators/export.py), [`generators/sqlexport.py`](../generators/sqlexport.py), [`analyzer/zonelist.py`](../analyzer/zonelist.py) | a version, a known short name | `export/<short>/`: renamed `.eqg`, maps, `.sql`, `INSTALL.txt`, a bundle zip |
| Textures | [`generators/textures/factory.py`](../generators/textures/factory.py) picks the provider per material: a pack that names it ([`packs/`](../packs), `[textures]`): an asked one, then `EQ_S3D_PACKS`', then by default [`packs/painted_all`](../packs/painted_all). A dungeon's surface none paints is drawn by the painters; a city's, wilderness ground and liquids by the Kenney library, itself a pack ([`generators/textures/library.py`](../generators/textures/library.py)), then the painters | a material name, the build's packs | pixels, packed as DDS in the `.eqg` and PNG in the `.glb` |
| glTF | [`exporters/gltf/`](../exporters/gltf), from `generate --gltf` in [`main.py`](../main.py) | the build's scene | `gltf/<name>.glb` in the build folder, for game engines; [`godot/`](../godot/README.md) walks it |

## Zone types and backends

| Zone type | Built by | Layout | Gate |
|---|---|---|---|
| `dungeon` | `BoxBackend`, which calls [`generators/geometry.py`](../generators/geometry.py) | Graph (default) or Classic | rooms reached from the safe point, corridors, Features, placed models |
| `city` | `BoxBackend` | Classic | the same |
| `wilderness` | `TerrainBackend`, which calls [`generators/wilderness/build.py`](../generators/wilderness/build.py) | none (open landscape) | the bowl gate: no fall out of the world, and the Spawn reaches the playable ground |
| `outdoor_dungeon` | `TerrainBackend`: a wilderness host with a box dungeon merged under a hill | Graph (default) or Classic, inside an Envelope | the bowl gate, plus every room reached from the outdoor Spawn |

All four types are defined and enabled ([`generators/zone_types.py`](../generators/zone_types.py)). Both backends sit in a
registry in [`generators/backends.py`](../generators/backends.py), and an unknown zone type falls back to the box backend.
There is no cave backend. A cave is a dungeon with the `cave` Purpose, drawn with the `rough`
wall style.

## The ZoneSpec (the IR)

The ZoneSpec lives in [`generators/zone_spec.py`](../generators/zone_spec.py). Everything after the plan reads and writes
this one structure. It round-trips through JSON, and every build saves it as `<name>.spec.json`.

| Part | What it holds |
|---|---|
| zone | `name`, `zone_type`, `style_profile`, `seed`, `rooms_seed`, `decor_seed`, `room_decor_seeds`, `dungeon_theme` (the Purpose), `dungeon_race`, `elemental_tint`, `winding`, `hall_length`, `safe_point`, `ambient_light` |
| `rooms` | `RoomSpec`: box (centre, size, floor height), materials, `role` and `graph_depth` (pacing), `semantic_type`, `kind`, `tags`, `district`, `outline` (the wall style's shape), `features`, `pois`, advisory hints |
| `corridors` | `CorridorSpec`: ends, floor heights, width, height, `steps` (stairs), `bridge`, `rough`, `wind` and `path` (winding), `transition`, `threshold`, `drop` (one-way) |
| `lights`, `regions`, `materials` | ZON lights; water, lava and zone-line volumes; `MaterialSpec` (texture, shader, colour, texel density) |
| `gates` | `GateSpec`: a lock on a corridor and its key room. It is advisory, and becomes an EQEmu door on Export |
| `districts` | `DistrictSpec`: Purpose, race, rooms, climax, Threshold corridor, palette, light mood |
| `wilderness`, `layout`, `sites`, `decor` | the landscape payload; the layout engine's record; Site and Decor settings |

## Build stages and hand-offs

A build runs World → Attach → Build → Decor → Pack ([`generators/world.py`](../generators/world.py),
[`generators/stages.py`](../generators/stages.py), [`generators/builder.py`](../generators/builder.py)). Pack makes the build's scene once and has the
exporters write every file from it. Each stage depends only on its seed and the earlier stages'
output, and saves that output beside the build:

| File | Stage | Read back by |
|---|---|---|
| `<name>.world.json` | World: terrain grid, Landform, Sockets (`root`, `hillside`, `ground`, `site`) | `scripts/stage.py` |
| `<name>.attach.json` | Attach: rooms and Sites on their Sockets, terrain edits | `scripts/stage.py` |
| `<name>.rooms.json` and the RoomContexts | the Rooms → Decor hand-off: what each room looks like to placement | room view, decor rebuild |
| `<name>.spec.json`, `<name>.request.json` | the spec that was built, and the request with the seeds used | rebuild, edits, export |
| `<name>.zone.json` | the sidecar: advisory data (pacing, Gates, POIs, quality, format, Districts, seeds, version) | the web page, export |
| `<name>.eqg`, `<name>.glb` | Pack: the client archive and the browser preview | the client, the web page, the format gate |
| `<name>.map.svg`, `maps/<name>*.txt` | the maps made after the gates pass | the web page, the client's map window |

Three seeds drive the stages: `seed` (World, trees), `rooms_seed` (rooms, Sites) and
`decor_seed` (Props). Each defaults to `seed`. When a gate fails, the pipeline rerolls only the
stage it blames, at most twice per World.

## Module map

| Folder | Owns | Biggest files (lines) |
|---|---|---|
| [`core/`](../core) | binary formats: the PFS archive (with EQ's CRC), TER, ZON, the WLD reader; [`core/paths.py`](../core/paths.py) keeps writes inside the output folder | [`core/pfs.py`](../core/pfs.py) 603, [`core/ter.py`](../core/ter.py) 478 |
| [`scene/`](../scene) | the Scene: a build's neutral output, and saving and loading it | [`scene/types.py`](../scene/types.py) 191, [`scene/store.py`](../scene/store.py) 100 |
| [`exporters/`](../exporters) | files written from a scene: [`exporters/eq/`](../exporters/eq) the `.eqg` (and reading one back), [`exporters/gltf/`](../exporters/gltf) the glTF for game engines, the browser preview and the sidecar | [`exporters/gltf/preview.py`](../exporters/gltf/preview.py) 366, [`exporters/gltf/__init__.py`](../exporters/gltf/__init__.py) 303 |
| [`packs/`](../packs) | asset packs: reading a pack's glTF models into scene models and its pictures for materials, measuring and checking them, the pack rules ([step 465](pillars/P-9-engineering/slices/S-465-packs/tasks.md)); and the packs that ship: the fixture Props and the accepted painted pictures ([`packs/painted_all/`](../packs/painted_all)) | [`packs/gltf.py`](../packs/gltf.py) 418, [`packs/__init__.py`](../packs/__init__.py) 367 |
| [`analyzer/`](../analyzer) | stock-zone measurement, the inspector, the walk gate (with the bowl gate), the closed check, the format gate, known short names, placed-model footprints, and stills of a zone for the blind look ([`analyzer/still.py`](../analyzer/still.py), [`analyzer/look_faults.py`](../analyzer/look_faults.py)) | [`analyzer/traverse.py`](../analyzer/traverse.py) 5974, [`analyzer/footprints.py`](../analyzer/footprints.py) 2373, [`analyzer/rof2check.py`](../analyzer/rof2check.py) 932 |
| [`ai/`](../ai) | controls → `ZonePlan` → `ZoneSpec`; the edit ops; the loader of the theme files ([`rules/themes/`](../rules/themes)); no geometry | [`ai/schema.py`](../ai/schema.py) 661, [`ai/expand.py`](../ai/expand.py) 479, [`ai/edits.py`](../ai/edits.py) 364, [`ai/themes.py`](../ai/themes.py) 254 |
| [`generators/`](../generators) | the IR, layout, content, geometry (the shapes in [`generators/mesh/`](../generators/mesh), one module per family, behind `MeshBuilder`, and a corridor's parts and its funnel in [`generators/mesh/passage/`](../generators/mesh/passage); the planners layout, the builder and the walk gate share in [`generators/shapes/`](../generators/shapes); what a build and a corridor keep besides the mesh in [`generators/mesh/context.py`](../generators/mesh/context.py)), textures, decor, Sites, trees, the scene converter, maps, quality, pipeline, versions, export | [`generators/geometry.py`](../generators/geometry.py) 2276, [`generators/layout.py`](../generators/layout.py) 10319, [`generators/decor/placement.py`](../generators/decor/placement.py) 3749, [`generators/semantics.py`](../generators/semantics.py) 3484 |
| [`rules/`](../rules) | data the generator reads, checked on load: [`rules/topology/`](../rules/topology), [`rules/walls/`](../rules/walls), [`rules/rooms/`](../rules/rooms), [`rules/tags/`](../rules/tags), [`rules/materials/`](../rules/materials), [`rules/lights/`](../rules/lights), [`rules/shapes/`](../rules/shapes), [`rules/doors/`](../rules/doors), [`rules/sites/`](../rules/sites), [`rules/zones/`](../rules/zones), [`rules/decor/`](../rules/decor), [`rules/packs.toml`](../rules/packs.toml); the rule editor's form templates are in [`rules/_templates/`](../rules/_templates) | [`rules/decor/rooms.toml`](../rules/decor/rooms.toml) 813 |
| [`styles/`](../styles) | measured style profiles per theme and biome, and the texture sheet | [`styles/dungeon.json`](../styles/dungeon.json) (10 zones), [`styles/cave.json`](../styles/cave.json) (8), [`styles/city.json`](../styles/city.json) (6) |
| [`server/`](../server) | the FastAPI app: generate, rebuild, edit, versions, room decor, export, version, the rule editor; [`server/browser.py`](../server/browser.py) runs the same app in the browser for the GitHub Pages build | [`server/app.py`](../server/app.py) 2569 |
| [`web/`](../web) | the browser app (TypeScript, Three.js), with the rule editor and texture pages | [`web/src/main.ts`](../web/src/main.ts) 1633, [`web/src/scene.ts`](../web/src/scene.ts) 1093, [`web/src/autoform.ts`](../web/src/autoform.ts) 1028, [`web/src/api.ts`](../web/src/api.ts) 903 |
| [`godot/`](../godot/README.md) | a small Godot project to walk a zone exported with `--gltf` | 2 scripts |
| [`scripts/`](../scripts) | stock surveys, sweeps, the stage runner, the link and pack checks, worktree helpers, [`scripts/task_status.py`](../scripts/task_status.py) | 75 scripts |
| [`tests/`](../tests) | pytest and Hypothesis tests, in tiers (quick, full, gate) | — |

## North-star rules

Most of these come from [`AGENTS.md`](../AGENTS.md) "North-star intent" and "Architecture
conventions". Every pillar follows them.

1. **Indistinguishable from a hand-crafted zone**: natural geometry over clean architecture.
2. **Classic–PoP look by default.** That era ships as `.s3d`/WLD. We read both formats and write `.eqg` (and glTF for game engines).
3. **Navigable**: every room is reachable by an EQ-scale player (slope at most 40°, step-up at most 3 u), proven on the mesh.
4. **No manual modelling**: everything comes from parameters, and zones are no longer built from a text prompt. Props are the one thing made by hand: models from asset packs ([step 465](pillars/P-9-engineering/slices/S-465-packs/tasks.md)), placed by parameters. Nothing a build makes comes from an EverQuest install.
5. **No API**: the controls and procedural textures need no keys and no network.
6. **Randomness is a feature**: a fresh seed per generate unless one is pinned; a pinned seed reproduces.
7. **Under about 5 minutes per generate.**
8. **Suggestions stay suggestions**: pacing, Gates, POIs and hints ride in the sidecar, never in geometry or collision.
9. **Z is up**, as in EverQuest; the web camera is set to match.
10. **The tool writes only under `output/`.** Installing into the client is the user's manual step.

## Product requirements

The product requirements are the umbrella spec's
[`docs/umbrella/requirements.md`](umbrella/requirements.md),
written `ZG-Req-<n>`. Each pillar's `PLAN.md` turns the ones it serves into pillar requirements
(`P-<n>-Req-<k>`) and names the parent. Draft requirements that the umbrella hasn't adopted
yet are listed in [the pillar README](pillars/README.md#proposed-product-requirements).

| Pillar | Product requirements |
|---|---|
| [P-1 Web app and controls](pillars/P-1-web-app/PLAN.md) | [ZG-Req-1](umbrella/requirements.md#requirement-1-explicit-generation-modes), [ZG-Req-2](umbrella/requirements.md#requirement-2-control-coverage-and-plan-normalisation), [ZG-Req-3](umbrella/requirements.md#requirement-3-zone-type-availability) |
| [P-2 Traversable](pillars/P-2-traversable/PLAN.md) | [ZG-Req-4](umbrella/requirements.md#requirement-4-traversability-gate), [ZG-Req-5](umbrella/requirements.md#requirement-5-walkable-connections), [ZG-Req-6](umbrella/requirements.md#requirement-6-wilderness-terrain-alignment), [ZG-Req-7](umbrella/requirements.md#requirement-7-natural-geometry-style-for-dungeons) |
| [P-3 Usable in RoF2 and EQEmu](pillars/P-3-rof2-eqemu/PLAN.md) | [ZG-Req-8](umbrella/requirements.md#requirement-8-export-time-short-name-takeover), [ZG-Req-9](umbrella/requirements.md#requirement-9-tier-1-rof2-format-check), [ZG-Req-10](umbrella/requirements.md#requirement-10-tier-2-eqemu-sql-export), [ZG-Req-11](umbrella/requirements.md#requirement-11-format-and-ir-round-trips) |
| [P-4 True-layout artifacts](pillars/P-4-true-layout/PLAN.md) | [ZG-Req-12](umbrella/requirements.md#requirement-12-mesh-derived-outline), [ZG-Req-13](umbrella/requirements.md#requirement-13-everquest-in-client-map-file), [ZG-Req-14](umbrella/requirements.md#requirement-14-true-layout-map-and-artifacts-in-the-web_app) |
| [P-5 EverQuest look and feel](pillars/P-5-look-and-feel/PLAN.md) | [ZG-Req-15](umbrella/requirements.md#requirement-15-era-fidelity-and-measured-conformance), [ZG-Req-16](umbrella/requirements.md#requirement-16-procedural-normal-maps), [ZG-Req-17](umbrella/requirements.md#requirement-17-textured-preview), [ZG-Req-33](umbrella/requirements.md#requirement-33-the-cave-purpose) |
| [P-6 Iterative feedback](pillars/P-6-iterative-feedback/PLAN.md) | [ZG-Req-18](umbrella/requirements.md#requirement-18-sessions-and-feedback-interpretation), [ZG-Req-19](umbrella/requirements.md#requirement-19-edit-application-and-acceptance), [ZG-Req-20](umbrella/requirements.md#requirement-20-history-undo-and-redo) |
| [P-7 Engaging every time](pillars/P-7-engaging/PLAN.md) | [ZG-Req-21](umbrella/requirements.md#requirement-21-composed-solvable-layout), [ZG-Req-22](umbrella/requirements.md#requirement-22-topology-control), [ZG-Req-23](umbrella/requirements.md#requirement-23-districts), [ZG-Req-24](umbrella/requirements.md#requirement-24-quality-gate), [ZG-Req-25](umbrella/requirements.md#requirement-25-quality_degraded-is-always-visible) |
| [P-8 World](pillars/P-8-world/PLAN.md) | proposed [ZG-Req-34](pillars/README.md#zg-req-34) to [ZG-Req-37](pillars/README.md#zg-req-37) |
| [P-9 Engineering](pillars/P-9-engineering/PLAN.md) | [ZG-Req-26](umbrella/requirements.md#requirement-26-determinism-and-fresh-seed-randomness) to [ZG-Req-32](umbrella/requirements.md#requirement-32-settled-design-constraints); proposed [ZG-Req-38](pillars/README.md#zg-req-38) to [ZG-Req-42](pillars/README.md#zg-req-42) |

## Where to read more

- The pillars and how the work is spread across them: [`docs/pillars/README.md`](pillars/README.md)
- Everything still open: [`OPEN.md`](../OPEN.md)
- Format gotchas and hard-won lessons: [`docs/LESSONS.md`](LESSONS.md)
- Authoring guides: [`docs/TOPOLOGY_RULES.md`](TOPOLOGY_RULES.md), [`docs/DECOR_RULES.md`](DECOR_RULES.md)
- Research verdicts: [`docs/RESEARCH.md`](RESEARCH.md)
- The re-architecture now under way: [`docs/REARCHITECTURE.md`](REARCHITECTURE.md)
- Loading an export on a local EQEmu server: [`docs/GUIDE.md`](GUIDE.md)
- Posting an update to Discord ([`scripts/discord_post.py`](../scripts/discord_post.py)): [`docs/updates/README.md`](updates/README.md)
- The original target design, partly out of date (each pillar's `DESIGN.md` says what is true now): [`docs/umbrella/design.md`](umbrella/design.md)
- House rules for these docs: [`docs/STYLE.md`](STYLE.md)

## Glossary

The umbrella spec has its own [glossary](umbrella/requirements.md#glossary), which writes names
with underscores (Zone_Plan, Traversal_Validator). These docs use the code's name where there is
one, and give the umbrella's word in brackets where it differs.

### Project and process

| Term | Meaning |
|---|---|
| Umbrella spec | [`docs/umbrella/`](umbrella): the whole-system requirements and target design. Its requirements are the product requirements (`ZG-Req-<n>`) |
| Pillar | One outcome the project serves (P-1 to P-9). Each has a folder under [`docs/pillars/`](pillars) |
| Step | One unit of roadmap work with its own spec, a slice under its pillar (`docs/pillars/<P-n>-<name>/slices/S-<step>-<name>/`). Steps are numbered upward from 1, plus 1b; the newest is step 465. Its slice ID is `S-<step>` (for example S-31), and its requirements are written `S-31-Req-2` |
| Slice | A step seen from the pillar it served. "Slice" and "step" name the same spec |
| Milestone ([M0](pillars/P-9-engineering/slices/S-M0-hygiene/tasks.md) to [M6](umbrella/design.md#delivery-plan)) | The umbrella's original delivery plan ([Delivery Plan](umbrella/design.md#delivery-plan)). M0 and [M1](pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md) were built as specs; [step 1b](pillars/P-4-true-layout/slices/S-1b-true-layout-artifacts/tasks.md) was [M2](umbrella/design.md#delivery-plan); the rest was replaced by numbered steps |
| Wave | A group of tasks inside the [M1](pillars/P-2-traversable/slices/S-M1-controls-traversability/tasks.md) spec (waves 1 to 6) |
| Pre-spec phase | Work done before specs existed (Phase 0 to 3, the web app, layout). Described in [`ROADMAP.md`](../ROADMAP.md) [Completed-work detail](pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#completed-work-detail) |
| Card, card format | A spec whose `tasks.md` is an index with one card file per task. The rules are in [`AGENTS.md`](../AGENTS.md), "Slices and cards" |
| Archive | A spec's `archive.md`: what landed, its numbered decisions and its follow-ups |
| Acceptance pass, look | A manual check in the 3D view, listed in [`docs/acceptance/`](acceptance/README.md), one file per slice. "Look skipped" means the user chose not to do it |
| Integration step | The single step, run from the main checkout, that writes the integration state ([`ROADMAP.md`](../ROADMAP.md), [`README.md`](../README.md), [`OPEN.md`](../OPEN.md) and the pillar files; [`AGENTS.md`](../AGENTS.md), "Trackers") after a branch lands, and opens and closes slices |
| Worktree | A separate git checkout for one agent's branch ([`scripts/new-worktree.ps1`](../scripts/new-worktree.ps1)) |
| Quick, full, gate tiers | The three ways the test suite is run; see [P-9 Engineering design](pillars/P-9-engineering/DESIGN.md#tests) |
| Sweep | A script or test that builds many seeds or settings and counts failures |
| Hypothesis | The property-based testing library the tests use; its `quick` and `thorough` profiles set how many examples it tries |
| Property N | A numbered correctness property in the umbrella design, for example [Property 38](umbrella/design.md#property-38-conformance-is-measured-and-in-range) |
| [Known Limitation](umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them) N | A numbered entry in the umbrella design's [Known Limitations](umbrella/design.md#known-limitations-as-built-findings-with-the-milestone-that-resolves-them) list |

### The pipeline and its files

| Term | Meaning |
|---|---|
| CLI | The command line: `python main.py` with its commands (`generate`, `export`, `--edit`) |
| API, API key | Here, a paid online service such as a language model or an image generator, and the key that unlocks it. The tool needs neither |
| ZonePlan [Zone_Plan] | The small plan the controls make ([`ai/schema.py`](../ai/schema.py)) |
| ZoneSpec, IR [Zone_Spec] | The full description of a zone as data, which every later stage reads ([`generators/zone_spec.py`](../generators/zone_spec.py)). IR stands for intermediate representation |
| Scene | A build's neutral output: meshes, materials, textures, models and where they stand, lights, volumes and markers, in EverQuest units with Z up and in no game's file format ([`scene/`](../scene)). The gates read it and every export is written from it |
| Exporter | A package under [`exporters/`](../exporters) that writes a scene as files for one game or engine: `eq` (the `.eqg`) or `gltf` |
| Draw | One candidate plan-and-layout the pipeline makes for a seed before building it |
| Gate | (1) The checks a build must pass to be shown: the walk gate, a dungeon's closed check and the format gate. (2) An advisory lock on a corridor plus the room that holds its key (`GateSpec`). The sense is clear from context; a lock is always written "Gate" with a capital |
| Walk gate [Traversal_Validator] | [`analyzer/traverse.py`](../analyzer/traverse.py) `validate`: floods the build's mesh from the safe point with a player-sized agent and fails if any room is unreachable |
| Bowl gate | The walk gate's check for landscapes ([`analyzer/bowl_gate.py`](../analyzer/bowl_gate.py)): no fall out of the world, and the Spawn reaches the playable ground |
| Closed check | Asks of a built dungeon whether a player standing in it can see out of it, and refuses it if so ([`analyzer/closed.py`](../analyzer/closed.py) `closed_report`) |
| Format gate [Format_Checker] | [`analyzer/rof2check.py`](../analyzer/rof2check.py) `check_eqg`: the named checks that the `.eqg` reads back and is well formed (Tier 1) |
| Tier 1, Tier 2 | The two levels of "usable in RoF2" ([umbrella decision 4](umbrella/design.md#decisions-made-in-this-revision)): Tier 1 is the automated format gate; Tier 2 is the EQEmu SQL plus a manual load in the game |
| Blame, reroll | On a gate failure the pipeline guesses which stage caused it and draws a new seed for that stage only |
| Pinned seed | A seed the user gave. It is never swapped, so if it fails, the generate fails |
| Quality bands, degraded | Ranges the quality metrics must fall in. A build outside them is "degraded": still shown, with a banner listing the metrics |
| Version | One build of a zone, stored in `output/web/<zone>/v<n>/`. Rebuilds and edits make the next version |
| Partial rebuild | A rebuild that reuses the parent version's saved stages and redoes only decor and later steps |
| Sidecar | The `<name>.zone.json` file next to a build, holding advisory data (pacing, Gates, POIs, quality, seeds) |
| Advisory data | Hints for a human author (pacing, Gates, POIs). They ride in the sidecar and never change geometry or collision |
| Build_Name | The lowercase name every file of a build carries: `gen_<timestamp>_<hex>`, or the CLI's name |
| Export | Copying a build under an existing client zone's short name, with SQL and install notes, into `export/<short>/` |
| Short name, takeover | A zone's internal client name (`arena`). RoF2's zone list is fixed in the client, so a new zone is installed by taking over an existing short name |
| Known_Zone_List | The 496 RoF2 short names the tool knows ([`analyzer/data/rof2_zones.json`](../analyzer/data/rof2_zones.json)) |
| Stage, hand-off | One of World, Attach, Build, Decor, Pack; the JSON file each saves for the next |

### File formats and games

| Term | Meaning |
|---|---|
| EQ, RoF2 | EverQuest; Rain of Fear 2, the client version the tool targets |
| EQEmu | The open-source EverQuest server. A zone needs rows in its database (`zone`, `doors`) to be entered |
| Classic–PoP | The game's eras from launch to Planes of Power (2002), the default look |
| GoD | Gates of Discord (2003), the first era to ship zones as `.eqg` |
| `.s3d`, WLD | The Classic–PoP zone archive and the mesh format inside it. Read by [`core/wld.py`](../core/wld.py), never written |
| `.eqg` | The later zone archive the tool writes: a PFS archive holding a TER, a ZON and textures |
| PFS | The archive container used by both `.s3d` and `.eqg`, with EQ's own filename CRC (a checksum) |
| TER | The terrain mesh file inside an `.eqg`: every triangle, its collision flag and material |
| ZON | The placement file inside an `.eqg`: models, objects, lights, regions |
| MOD, `.mod` | A model file (a tree, a Structure, a Prop) placed by the ZON |
| DDS | The texture image format the client reads |
| GLB | The 3D file the browser preview loads (`<name>.glb`) |
| glTF | The open 3D format game engines read. `generate --gltf` writes the whole zone as `gltf/<name>.glb` in the build folder, solid walls included; the browser preview one folder up is not that file |
| `AWT` region | A ZON region that marks water |
| `ztype` | An EQEmu `zone` table column for the zone's type (indoor, outdoor and so on) |
| u | One EverQuest unit, about one foot. A player is about 6 u tall |
| H | The body height of a race in units. Room and corridor sizes are given in multiples of H |

### Layout and content

| Term | Meaning |
|---|---|
| Classic layout, TinyKeep | The original layout engine: scatter rooms, push them apart, join them by a spanning tree plus some loops |
| Graph layout, rule set | The default layout engine: grows a room graph by rewriting rules read from TOML files under [`rules/topology/`](../rules/topology) (rule sets such as `classic_eq` and `warren`) |
| Layer (rules) | A TOML file merged over a base rule file (by theme, race, request) |
| Room graph | Rooms as nodes and corridors as edges |
| Pacing roles | Labels from the room graph: entrance, hub, dead end, climax |
| Level | A whole-number floor height band in a Graph layout. Stairs and Bridges join Levels |
| Verticality | How many Levels a layout uses: flat, moderate or dramatic |
| Winding | The 0 to 2 scalar for how much rough corridors wander |
| Hall length | The 0.5 to 3 scalar for how far apart rooms sit |
| Bridge | A corridor that crosses over a lower room through a shaft in its ceiling |
| Switchback | A stair of two half-height flights and one landing |
| Drop | A one-way link: a fall of 6 to 80 u between Districts, never the only way back |
| Purpose [theme, archetype] | What a dungeon is for (`fortress`, `tomb`, `cave` and 9 more). Stored in the legacy field `dungeon_theme` |
| Race | Who built the place; sets scale through H. Stored in `dungeon_race` |
| Element [tint] | A water, lava or ice overlay. Stored in `elemental_tint` |
| District | A group of rooms with one Purpose, race, palette, light mood and climax |
| Threshold | The corridor that joins two Districts |
| Intrusion, breach | A younger District breaking into its host District through up to 3 breaches |
| Box | A room's rectangle from the layout. Shared code (routing, Gates) reads only the Box |
| Outline, Cell | The shaped floor plan drawn inside a Box, made from Cells |
| Wall style | `built` (straight), `hewn` (uneven facets) or `rough` (Voronoi cells, cave-like) |
| Throat | The stretch of floor a doorway needs; also, in caves, a short link where two rooms open into each other |
| Scales: Finish, Structure, Clutter | Three 0 to 10 scores per room. Finish sets the wall style; Structure and Clutter set how much solid structure and loose stuff a room holds |
| Coherence | How strongly a room's Scales lean toward its neighbours' |
| Feature | Solid structure in a room: pillar, boulder, dais and kin. The gate judges it |
| Spine | The paths joining a room's doors; Features keep off it |
| Transition: Seam, Frame, Breach | What a corridor carries where two wall styles meet |
| POI | Point of interest: an advisory spot in the sidecar |
| Prop | A model placed as decor, from an asset pack ([step 465](pillars/P-9-engineering/slices/S-465-packs/tasks.md)) |
| Asset pack | A folder of glTF models with a `pack.toml` that says what kind of Prop each is ([`packs/`](../packs), [`rules/packs.toml`](../rules/packs.toml)). `python scripts/check_pack.py <folder>` says what is wrong with one |
| Catalogue | The models a build may place, each with its tags (Category, kind, Mount, Set): the asset packs' it reads ([`generators/decor/catalogue.py`](../generators/decor/catalogue.py)) |
| RoomContext | How decor placement reads a room: its floor, walls and doors, the same way the gate sees them |
| Site | A small built place in a wilderness: camp, hut, farmstead, watchtower, shrine, ruin |
| Structure | A building or object a Site is made of, written as a `.mod` |
| Group | A cluster of point Sockets where Sites gather, as stock hamlets do |
| Inhabitant | Who lives at a Site (human, orc, gnoll, centaur); weights the kinds drawn |
| Footprint | The ground a placed model occupies; the gate checks it doesn't block the way (`footprint_cut`) |
| Enterable | A placed model the player can walk into; its opening must be at least 8 u wide and high |

### Landscape and World

| Term | Meaning |
|---|---|
| Wilderness | An open outdoor zone (`wilderness`), built as a landscape, not rooms |
| Design_Matrix | The coarse grid of cell types (plains, river, cliff, rim, lava, zone-line gap, water) that shapes a wilderness |
| Bowl | The wilderness edge: mountain slopes and invisible walls that keep the player in |
| Spawn | Where the player enters a landscape |
| Safe point | Where the player appears; the walk gate floods from it |
| World | The first stage: the terrain, water, Spawn, Landform and Sockets of one zone ([`generators/world.py`](../generators/world.py)) |
| Socket | A typed attach point the World offers: `root`, `hillside`, `ground`, `site`, `door` (reserved) |
| Landform | A placed land shape, such as an outdoor dungeon's host hill (Host_Hill) |
| Envelope | The 3D space an outdoor dungeon must fit in: the hill's footprint, a floor limit, the surface less a Rock_Cover |
| Entrance: Apron, Tunnel, Mouth | An outdoor dungeon's way in: a trench (Apron), a one-cell Tunnel into the hill, and its opening (Mouth) |
| Zone line | A crossing from one zone into another. Not built yet |
