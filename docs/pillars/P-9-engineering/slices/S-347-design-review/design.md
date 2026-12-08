# Design — S-347 Design review (roadmap step 347)

Written at master `97848baf` (2026-12-07) for [S-347-Req-1](requirements.md#s-347-req-1) and
[S-347-Req-2](requirements.md#s-347-req-2). Read only: nothing here changes code. The numbers come from
[`scripts/design_metrics.py`](../../../../../scripts/design_metrics.py) (sizes, imports, long functions, churn,
conflicts) and one quick-tier run with `--durations=40` and the build log
([`scripts/build_log_report.py`](../../../../../scripts/build_log_report.py)); the raw output is in the task 1 commit body.
The user chooses which proposals become steps ([task 3](tasks.md)).

## The pipeline as built

```
 server/app.py _generate (275 lines) ─┐
 main.py generate ────────────────────┤
                                      v
 ai/  planner → ZonePlan → expand.plan_to_spec (158 lines)
                                      v
 generators/  layout.LayoutGenerator (one class: 6,627 lines, 153 methods)
              · layout_engine (Classic | Graph over topology/)  · districts · semantics (2,668)
              · outdoor_dungeon.plan_dungeon (466 lines)  · wilderness/ (6,570)
                                      v
                               ZoneSpec (the IR)
                                      v
 pipeline.generate_validated (342 lines): Draws, quality, attempts, blame, budget
   └ builder.ZoneBuilder.build (318 lines, 30 lazy imports):
        ladders → backend (geometry.MeshBuilder: 3,423 lines, 89 methods | wilderness TER)
        → stages (World, Attach) → Sites, trees, Decor, doors, ladders' models
        → ZON → textures → Pack → sidecar → GLB
   └ gates: analyzer/traverse.validate (5,925 lines) + footprints + rof2check
   └ maps: mapgeom, mapview.render_map_svg (409 lines), eqmap
```

### What is healthy

- **One IR.** Every stage reads and writes `ZoneSpec`; it round-trips through JSON and the saved
  hand-offs (`world.json`, `attach.json`, `rooms.json`, `spec.json`) let a stage rerun alone.
- **The core formats are small and separate.** `core/` is 3,217 lines in 9 modules, imports nothing
  above it, and is the most stable package (no `core/` file is in the churn top 20).
- **Backends and layout engines sit behind registries** (`generators/backends.py` `backend_for`,
  `layout_engine.LayoutEngine`), and topology, walls, rooms, Sites and decor are rule data under `rules/`.
- **Determinism is guarded.** Sub-seeds are salted with `zlib.crc32` (for example the ladders' `:ladders`
  salt, so a new draw doesn't move older ones), and goldens pin spec and `.eqg` hashes
  ([`tests/test_layout_engine.py`](../../../../../tests/test_layout_engine.py),
  [`tests/test_topology_levels.py`](../../../../../tests/test_topology_levels.py),
  [`tests/test_material_names.py`](../../../../../tests/test_material_names.py),
  [`tests/test_decor_builds.py`](../../../../../tests/test_decor_builds.py)) plus the recorded corpora
  (`scripts/record_rooms.py --check`, `scripts/record_worlds.py --check`). These are what make a pure move provable.
- **Code merges rarely conflict.** Of 683 merges, 67 conflicted, and only 2 of those in code (both
  `generators/geometry.py`); see "Hot files" below.

## Measurements

### Sizes

90,323 lines in 117 modules. By package: `generators` (top level) 45,147 in 45 modules, `analyzer` 11,003 in 9,
`generators/wilderness` 6,570, `generators/decor` 5,882, `generators/topology` 4,666, `ai` 3,295, `core` 3,217,
`generators/sites` 3,122, `generators/textures` 2,839 in 15, `server` 2,379 in 2.

24 modules are 1,000 lines or more. The top three hold 23 % of all code:

| Module | Lines | Shape |
|---|---|---|
| [`generators/layout.py`](../../../../../generators/layout.py) | 7,917 | one class, `LayoutGenerator`, 6,627 lines, 153 methods |
| [`generators/geometry.py`](../../../../../generators/geometry.py) | 7,002 | 2,400 lines of stair, well, rail, spiral, pit and Bridge *plans* (pure functions, lines 64–2460); `MeshBuilder`, 3,423 lines, 89 methods; 1,100 lines of door, sill, water, lava and polygon helpers |
| [`analyzer/traverse.py`](../../../../../analyzer/traverse.py) | 5,925 | 136 functions, 17 small classes: geometry primitives, walk surface, reach (drops, swims, climbs), room checks (outline, features, transitions), corridor checks, connectors, report |
| then | 2,371–2,939 | `decor/placement` 2,939, `outdoor_dungeon` 2,780, `semantics` 2,668, `server/app` 2,378, `analyzer/footprints` 2,371 |

31 functions run over 150 lines (7,671 lines in all). The longest: `outdoor_dungeon.plan_dungeon` 466,
`LayoutGenerator._seat_intruder` 439, `LayoutGenerator._generate_once` 421, `mapview.render_map_svg` 409,
`traverse.check_connector` 392, `traverse.build_walk_surface` 377, `pipeline.generate_validated` 342,
`ZoneBuilder.build` 318, `wilderness.matrix.build_matrix` 283, `LayoutGenerator._resolve_conflicts` 280,
`server.app._generate` 275.

### Import graph

567 internal import edges: 326 at module level and 241 only inside functions (lazy imports, mostly
there to dodge a cycle or import time). Module-level cycles: `ai` ↔ `ai.llm_planner` ↔ `ai.planner`, and
`textures.painters` ↔ `painters.stone`. Counting the lazy imports, **54 modules form one strongly connected
component** spanning `ai`, `analyzer` and `generators` (plus `wilderness.matrix` ↔ `wilderness.synth`).

| Fan-in (modules importing it) | | Fan-out (internal modules it imports) | |
|---|---|---|---|
| `generators.zone_spec` | 31 | `generators.builder` | 38 (30 lazy) |
| `core.ter` | 29 | `server.app` | 29 (15 lazy) |
| `generators.semantics` | 24 | `generators.wilderness.build` | 24 (14 lazy) |
| `generators.geometry` | 23 | `generators.outdoor_dungeon` | 18 |
| `ai.schema` | 19 | `ai.expand`, `generators.layout`, `generators.pipeline` | 17 each |

Layering breaks:

- **The gate imports the builder.** `analyzer/traverse.py` imports `MeshBuilder`, `_bridge_slots`,
  `_door_openings` and `_solid_ring` from `generators.geometry`, plus `routing`, `outline`, `semantics`,
  `room_features`, `topology.embed` (7 of them lazily). `analyzer/floor_seams.py` imports
  `transitions._doorways`. The gate re-derives the builder's plans by calling the builder.
- **`generators` imports `ai`.** `room_scales` and `decor.catalogue` import `VALID_DUNGEON_*` from `ai.schema`;
  `edits` imports `ai.edits` and `ai.schema`; `builder` and `pipeline` import `ai.schema` lazily. `ai.expand`
  imports `generators`, so the two packages are one cycle.
- 71 private names (`_x`) are imported across 40 module pairs (top: `decor.rules`, `sites.rules` and
  `decor.catalogue` take 13 from `topology.ruleset`; `room_context` 4 from `geometry`; `stages` 4 from
  `outdoor_dungeon`; `traverse` 3 from `geometry`).

### Hot files (churn by step)

2,765 non-merge commits, 289 slices with code commits (by `Task:` trailer):

| Code file | Slices | Commits | Task `Owns` naming it |
|---|---|---|---|
| `generators/layout.py` | 76 | 158 | 102 |
| `generators/geometry.py` | 53 | 98 | 78 |
| `analyzer/traverse.py` | 47 | 91 | 60 |
| `server/app.py` | 42 | 67 | 49 |
| `generators/builder.py` | 37 | 72 | 56 |
| `generators/mapview.py` | 31 | 38 | 37 |
| `generators/outdoor_dungeon.py` | 28 | 56 | 55 |
| `ai/expand.py` | 24 | 44 | 35 |

Pairs most often changed by one slice: `geometry` + `layout` 22, `traverse` + `geometry` 20, `main.py` +
`server/app` 19, `ai/expand` + `server/app` 18, `builder` + `server/app` 18, `ai/schema` + `server/app` 17,
`ai/expand` + `ai/schema` 16. Two clusters: **layout–geometry–gate** (a new shape is planned, built and then
judged in three big files) and **control plumbing** (`ai/schema`, `ai/expand`, `main.py`, `server/app` and
the web's `api.ts`, `address.ts`, `panel.ts`, `main.ts`). One control, `hidden_walls` (step 329), is named in
12 files: 8 Python, 4 TypeScript.

### Merge conflicts

Every merge was re-merged in memory (`git merge-tree --write-tree`). 67 of 683 conflicted:

| File | Conflicted merges |
|---|---|
| `docs/acceptance/README.md` | 52 |
| `tests/test_layout_engine.py` (the golden hashes) | 10 |
| `tests/fixtures/rooms/*.json` (the recorded corpus) | 9 over 5 files |
| `tests/test_site_builds.py` | 4 |
| `generators/geometry.py` | 2 |
| others (one each) | 9 |

So the big code files cost **serialisation, not conflicts**: a step that owns `generators/layout.py`
(102 tasks have) cannot run beside another that does, so steps queue even when they touch different
methods. The textual conflicts are in shared, append-only lists: the acceptance index (every slice appends a
row at the table's end) and the golden tables.

### Test time

One quick-tier run, alone under `scripts/heavy.py`, `-n auto`, `--durations=40`, `EQ_S3D_BUILD_LOG` on:
**5,070 passed in 532 s**. [`AGENTS.md`](../../../../../AGENTS.md) "Tests" and the
[P-9 DESIGN](../../DESIGN.md#tests) still say ~210 s and 3,029 tests: the quick tier has grown 67 % in tests
and 2.5 times in wall time since [step 28](../S-28-test-speed/tasks.md) measured it.

- **The 40 slowest quick tests take 1,310 s of worker time**, every one over 17 s, though the `slow` marker
  (`pytest.ini`) says a test of 10 s or more is slow. By file: `test_mapview_layers` 575 s in 19 tests (its
  label and District-region sweeps), `test_covered_floors` 138 s in 4, `test_intrusion` 101 s in 3,
  `test_layout_levels` 91 s (one module fixture's setup), `test_corridor_clearance` 58 s, `test_edits_outdoor`
  56 s, `test_decor_placement` 48 s (two fixture setups), `test_site_bands` 46 s, `test_district_races` 43 s.
- **Builds are not the main cost.** The build log counts 338 `build`/`generate_validated` calls, 258 distinct,
  534 s of worker time; repeats are 80 calls and 91 s (top: `test_versions` 14 s, `test_winding_words` 12 s,
  `test_texture_control` 9 s, `test_hall_length_words` 7 s). The slow quick tests above mostly make layouts
  (Draws) and maps, not `.eqg` builds, and the build log doesn't see them.

## Where the docs and the code disagree

| Doc | Says | The code |
|---|---|---|
| [`docs/ARCHITECTURE.md`](../../../../ARCHITECTURE.md) module map | `traverse.py` 3,854, `layout.py` 4,643, `geometry.py` 2,147, `decor/placement.py` 2,532, `server/app.py` 1,967, `footprints.py` 1,171 lines; 31 scripts | 5,925; 7,917; 7,002; 2,939; 2,378; 2,371; 58 scripts |
| ARCHITECTURE header and every pillar `DESIGN.md` header | "checked against the code at master `c3d9b99` (2026-11-27)" | each has been appended to by later steps without moving the stamp, so the stamp no longer says what was checked |
| ARCHITECTURE glossary, "Step" | "Steps are numbered 1 to 35, plus 1b" | steps run to 347 |
| ARCHITECTURE glossary, "Card, card format" | rules in `AGENTS.md` "Card-format specs" | the section is "Slices and cards" |
| ARCHITECTURE glossary "Zone line"; [P-8 DESIGN](../../../P-8-world/DESIGN.md) "Not yet" | "Not built yet"; "no zone lines" | the same P-8 DESIGN (step 326) builds a zone line's `ATP` box on the invisible wall, and `generators/` names zone lines in 166 places |
| [P-2 DESIGN](../../../P-2-traversable/DESIGN.md) "Making geometry walkable" | ladders: "none are generated yet" | the next paragraph (step 308) and `generators/ladders.py` generate them |
| [P-1 DESIGN](../../../P-1-web-app/DESIGN.md) "CLI" | the CLI "has no flags for theme, race, tint, winding or hall length" | `main.py` has `--dungeon-theme`, `--dungeon-race`, `--elemental-tint`, `--winding`, `--hall-length` (and `--hidden-walls`, which the list omits) |
| ARCHITECTURE "Build stages" | World → Attach → Build → Decor → Pack | `ZoneBuilder.build` also places ladders (before the geometry), doors and ladder models, and draws textures between Decor and Pack; these are not named stages and have no hand-off |
| [`AGENTS.md`](../../../../../AGENTS.md) "Where things are" | `generators/`: "`geometry.py` (box backend)" | the box backend is `backends.BoxBackend`; `geometry.py` is also the stair, well, pit and Bridge planner the layout and gate call |

LESSONS checked: the routing, ramp (`MAX_SEG_RISE = 2.5`), elevation and test names it cites all exist.

## Proposals, ranked

Ranked by value over risk. "Byte-identical" is proved the same way for every move: the spec and `.eqg`
goldens in `test_layout_engine`, `test_topology_levels`, `test_material_names`, `test_decor_builds` and
`test_site_decor_builds` unchanged, `record_rooms.py --check` and `record_worlds.py --check` clean, and the gate
tier passing the same count. A pure move cannot change an RNG's call order, so a golden that moves is a bug in
the move, not a re-record.

### 1. Stop the append-only conflicts (S, 1 step, no risk to builds)

- **What**: `.gitattributes` gets `docs/acceptance/README.md merge=union` (git's built-in union driver keeps
  both sides' added rows). The golden hashes in `tests/test_layout_engine.py` move to one small JSON file per
  label (`tests/goldens/layout_engine/<label>.json`) read by the test, so two steps re-recording different
  goldens touch different files; the room corpus already is one file per recording.
- **Benefit**: 62 of the 67 conflicted merges (52 acceptance, 10 goldens) would have merged clean. Every batch
  merge the lead does gets faster.
- **Risk**: union can keep two edits of the *same* row; rows are appended, never edited, so that has not
  happened. Builds untouched.
- **Unblocks**: nothing new runs in parallel, but the lead's merge step stops being hand work.

### 2. `analyzer/traverse.py` into a package (M, 2 steps, low risk)

- **What moves**: `analyzer/traverse/` with `geom.py` (primitives, lines 533–1170), `surface.py`
  (`build_walk_surface`, headroom, walls; 1167–1900), `reach.py` (flood, drops, swims, climbs; 1901–2626),
  `rooms.py` (`check_outline`, `check_features`, `check_transition`; 2627–3700), `corridors.py` (continuity,
  conflicts; 3721–4660), `connectors.py` (`check_connector`, stairs, Bridges; 4684–5530), `report.py` (`Shell`,
  `shell_report`, `validate`). `__init__.py` re-exports every name the 73 test files and other modules import
  (5 private names among them). Step 2 makes the three `geometry` privates it imports (`_bridge_slots`, `_door_openings`, `_solid_ring`)
  public names in the
  geometry plan module (see 3).
- **Byte-identical**: the gate writes no bytes; the goldens and the gate tier's pass count prove the verdicts.
  Two tests monkeypatch traverse names and `footprints.check_room_props` is patched 5 times; each patch target
  is checked to be where the name is looked up.
- **Benefit**: 47 slices touched traverse; connector work (stairs, ladders, Bridges), room checks and
  corridor checks become three owners.
- **Why first of the big three**: it is all module-level functions, so it is a cut-and-paste with imports.

### 3. `generators/geometry.py` into a package (M–L, 3 steps, low–medium risk)

- **What moves**: the pure plans to `generators/geometry/plans/` (`stairs.py`: stair, tower, switchback, well,
  rail; `spiral.py`; `pits.py`: pit ramp, dug ramp; `bridges.py`), the post-`MeshBuilder` helpers to
  `doors.py` (openings, sills, hidden walls), `water.py` (flood, lava, lavafall, vent), `poly.py` (ear clip,
  clip, plane z). `MeshBuilder` is split by mixins (`rooms`, `corridors` with `_emit_route` and the legs,
  `stairs` with wells and rails, `pits`) assembled in `mesh.py`; `__init__.py` re-exports.
- **Byte-identical**: the goldens hash the `.eqg`, so they catch any change in emit order. The 5 tests that
  patch `geometry.well_pick` move their target to the plan module (the one test edit).
- **Benefit**: 53 slices, 78 task `Owns`. Plans are what `layout` and the gate call, so `traverse` and
  `room_context` import plans, not the mesh builder (fixes the layering break above). Stair work, water and
  lava, and door work stop queueing on one file.

### 4. `LayoutGenerator` into mixins, then into functions (L, 4 steps, medium risk)

- **What moves** (step 1, mixins in `generators/layout/`): `core.py` (`__init__`, `generate`,
  `_generate_once`; ~800 lines), `districts.py` (District races and halls, intruders, breaches;
  lines 2084–4316, ~2,200), `gating.py` (`_apply_gating`, `_apply_pacing`), `separate.py` (separation, throats,
  crossings, `_resolve_conflicts`; ~900), `elevation.py` (assign, relax, project, fit, stacked; ~500),
  `links.py` (corridors, drops, returns, hidden walls, entries; ~600), `vertical.py` (storeys, stair shapes,
  shafts, Bridges, reroutes; ~900), `dress.py` (materials, lights, wall points). `LayoutGenerator` becomes
  `class LayoutGenerator(DistrictsMixin, SeparateMixin, ...)`; `self.` calls and the 4 tests that patch
  `LayoutGenerator._add_breaches` work unchanged.
- **Later steps**: break `_seat_intruder` (439) and `_generate_once` (421) into named phases; move state that
  only one mixin reads into that mixin's own small object.
- **Byte-identical**: a pure move; the spec goldens catch any drift.
- **Benefit**: the most-touched file (76 slices, 158 commits, 102 `Owns`). Districts, elevation and vertical
  travel are the three areas steps own most, and they become separate files.
- **Risk**: mixins share one `self`, so it is a file split, not a decoupling; that is the follow-on steps' job.

### 5. One table for controls (M, 3 steps, low risk to builds)

- **What**: a `Control` record (name, type, range, default, zone types it applies to, CLI flag, spec field,
  help) in a leaf module, from which `ai/schema.ZonePlan.from_controls`, `server/app.py`'s field checks, `main.py`'s
  argparse and `/api/controls` are generated. The web reads the list from `/api/controls` instead of hand-listing it.
- **Byte-identical**: no geometry. The planner goldens (`test_planner.test_controls_golden`) and the API tests prove
  the request side.
- **Benefit**: the `main.py` + `server/app`, `ai/schema` + `server/app` and `ai/expand` + `ai/schema` pairs (16–19
  slices each). A new control (`hidden_walls`: 12 files) becomes the table row plus the code that reads it.

### 6. Placed layers and feature kinds behind registries (M, 2–3 steps, medium risk)

- **Layers**: `ZoneBuilder.build` threads five placed kinds (trees, Sites, Props, doors, ladders) through ZON
  objects, model textures and the sidecar by hand. A `Layer` record (models, textures, ZON objects, sidecar
  block) in a list, walked in today's order, makes a new placed kind one module. The order is what keeps the
  bytes; the goldens check it.
- **Feature kinds**: `"dais"` is branched on in 9 modules (geometry, traverse, mapgeom, mapview,
  decor/placement, room_context, room_features, room_layouts, topology/draw). A `FeatureKind` table in
  `room_features.py` (solid or cut, how the map draws it, decor keep-out) answers the yes/no questions in one place.
- **Benefit**: step 308 (ladders) touched builder, pipeline, zone_spec, geometry and traverse; step 328 (floor
  features) touched 9 files.

### 7. Untangle the layers (S, 1–2 steps, low risk)

- **What**: the vocabulary constants (`VALID_DUNGEON_THEMES`, `VALID_DUNGEON_RACES`, `SEED_MAX`, `DEFAULT_DECOR`)
  move to a leaf module that `ai.schema` re-exports, so `generators` stops importing `ai`; `generators/edits.py`'s
  use of `ai.edits` goes through a parameter. With proposal 3 the gate imports plans, not `MeshBuilder`.
  `scripts/design_metrics.py --only imports` is the check: the 54-module cycle should split.
- **Benefit**: fewer lazy imports (241), a shorter cold import, and a precondition for 2–4 staying clean.

### 8. Name the stages in the build (L, 3+ steps, medium–high risk)

- **What**: `ZoneBuilder.build` (318 lines, 30 lazy imports), `pipeline.generate_validated` (342) and
  `server.app._generate` (275) become a list of named stages (Ladders, Geometry, World and Attach, Layers,
  Textures, Pack, Sidecar, Maps), each a function from its inputs and seed to a hand-off, the same list
  `scripts/stage_timings.py` times. Server and CLI share one request-to-build function.
- **Benefit**: a new stage or layer doesn't touch the orchestrators; partial rebuilds read the stage list.
- **Risk**: the orchestrators hold the reroll and blame logic; this is the one proposal that needs care beyond a move.
  Do after 6.

### 9. Docs catch-up (S, 1 step, in the close or a docs step)

The table in "Where the docs and the code disagree": refresh the ARCHITECTURE module map from
`design_metrics.py --only sizes`, drop the stale "checked at `c3d9b99`" stamps (or restamp them), fix the
zone-line, ladder and CLI lines. These are integration-state files, so the lead does it.

### 10. Test cost

(S–M, 2 steps, no risk to builds)

- **Re-tier by the rule already written.** Mark `slow` every quick test the run above timed at 10 s or more
  (the 40 listed are all over 17 s), as `pytest.ini` defines `slow`. They still run in full. The 40 alone are
  1,310 s of worker time, about a fifth of the quick tier's (532 s on 12 workers); the list comes from a `--durations=0` run.
- **Share the layout Draws.** `test_mapview_layers` makes the same seeded graph layouts for several tests
  (labels apart, regions not overlapping, label stacking over the same `graph30-intrusion` and sweep seeds);
  one module fixture per seed, as `shared_results` does for builds, cuts most of its 575 s. Extend
  `EQ_S3D_BUILD_LOG` to log `plan_to_spec` calls too, so repeated Draws are counted like repeated builds.
- **Update the tier table** in `AGENTS.md` and the P-9 DESIGN with the new measure (the lead's integration step).
- **Byte-identical**: tests only; no generator code moves.

## Suggested order

1 (any time, no code), then 7 and 2 together (disjoint files), then 3, then 4. 5 and 6 are independent of the
splits and can run beside them; 8 last. Steps 2–4 should each run with no other step owning the file being
split, then land and merge at once, so in-flight branches rebase onto the package once.
