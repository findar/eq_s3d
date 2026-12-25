# Re-architecture plan

A handoff for the agent that leads this work. It says what to change, in what order, and how to
know each step worked. It was written on 2026-12-20 against master `8c42de8b`, from a read of the
code and docs; nothing in it was built or run. Check every file and line it names against the
code before acting on it ([`AGENTS.md`](../AGENTS.md), "Working a task").

Status: **draft 5.** Draft 3 was accepted after three review rounds. Since then the owner
decided D-4 (props come from asset packs, [phase 4b](#phase-4b-props-from-asset-packs)) and D-2
(AI textures go; texture art comes as sheets in packs,
[phase 4c](#phase-4c-texture-sheets-from-packs)). The review log is at
[the end](#review-log).

## Why

The project is changing what it is for. Until now it made EverQuest zones from a prompt. From
here it is a **level generator with a neutral output**, of which an EverQuest `.eqg` is one
export and a glTF scene for game engines (Godot first) is another. It will also be the base of
a later content tool, so it has to be usable as a library.

Today it is not:

| Problem | Evidence |
|---|---|
| The mesh is an EverQuest file type, inside the generator and between its stages | `MeshBuilder` keeps `core.ter` `Vertex`, `Polygon` and `Material` objects ([`generators/geometry.py`](../generators/geometry.py), the import at line 25). The terrain path builds the same lists without `MeshBuilder` ([`generators/wilderness/build.py`](../generators/wilderness/build.py)). Sites, vegetation and decor are handed the built `TerFile`. 27 files in `generators` import `core` |
| One function writes every output | `ZoneBuilder.build` writes TER, ZON, DDS, EQG, GLB and the sidecar inline, needs an output folder and changes the spec it is given ([`generators/builder.py`](../generators/builder.py)) |
| The walk gate reads the archive | `_traversal_report` opens the `.eqg` for the TER, the ZON and the placed models ([`generators/pipeline.py`](../generators/pipeline.py)) |
| The browser preview is made from the EverQuest archive object | the GLB and sidecar writers live in `core/eqg.py` (phase 3 deleted it) |
| Packages import each other in a ring | `generators` and `ai`, `generators` and `analyzer`; about 340 imports inside functions hide the rings |
| Two classes hold most of the generator | `MeshBuilder` (5,744 lines, 122 methods) and `LayoutGenerator` (8,557 lines, 182 methods) |
| Nothing can be installed | no `pyproject.toml`; 45 places find `rules/`, `styles/` and `assets/` from the repo root |
| The spec has no version | [`generators/zone_spec.py`](../generators/zone_spec.py) has no schema version; `wilderness` and `layout` are untyped dicts; an unknown zone type builds as a dungeon |
| The library is the web server | version numbers and rebuild live in [`server/app.py`](../server/app.py); the CLI's `--edit` imports the server ([`main.py`](../main.py)) |
| Tests don't run on push | the only workflows are Pages and the texture gallery; 58 test files name `EQ_PATH` |
| Props are EverQuest's art | decor and swinging doors are stock models copied from the user's install at build time ([`generators/decor/stock.py`](https://github.com/findar/eq_s3d/blob/caa17cca/generators/decor/stock.py), [`generators/doors.py`](../generators/doors.py)), chosen from an 8.9 MB catalogue of 4,651 stock models; the build's output depends on whether an install is present; they can't ship to another engine |
| A prompt layer no longer wanted | `ai/rule_planner.py`, `ai/llm_planner.py`, `ai/planner.py`, `ai/llm_edits.py`, and prompt mode in the server, page and CLI |

## The approach in one paragraph

Cut the seam **at the build's edge first**, and leave the generator's insides alone until that
works. The build already ends with everything in memory: the zone `TerFile`, the generated
models, the placements and the texture images. A converter turns that into a neutral **scene**.
The exports and the walk gate then read the scene. That gives a neutral output, glTF and a
library early, with no change to what any build makes. Only after that are the two big classes
split, one family at a time, and the EverQuest types pushed out of the generator's insides.

## What the owner decides first

D-1 to D-7 are decided: the owner took every default on 2026-12-21. D-9 was decided on 2026-12-22. D-8 is open.

| ID | Question | Decision |
|---|---|---|
| D-1 | Is EverQuest still a first-class output that must keep working? | **Decided: yes** |
| D-2 | Does the AI texture provider go with the prompt layer? | **Decided: yes.** Texture art comes instead as texture sheets in asset packs ([phase 4c](#phase-4c-texture-sheets-from-packs)); the procedural textures stay as what a build draws when no pack covers a material |
| D-3 | Do the edit ops stay as controls when the text interpreter goes? | **Decided: yes** |
| D-4 | Where do props come from? | **Decided: no EverQuest props at all.** Props come from asset packs the owner sources, loaded from disk as ordinary models, and export whole to every target. The stock-model import, its catalogue and the build's use of an EverQuest install are removed ([phase 4b](#phase-4b-props-from-asset-packs)) |
| D-5 | A new priority in [`GOALS.md`](../GOALS.md) that this work serves, above the look-and-feel priorities | **Decided: yes.** It is [Priority 0](../GOALS.md#priority-0), numbered so that the older `Serves:` lines still name what they served |
| D-6 | The slices waiting on a look (83 at the time of writing) | **Decided:** drop the ones later work replaced; the rest are looked at in batches, and no new look-and-feel slice opens until under 10 wait |
| D-7 | One top-level package name in place of `core`, `generators`, `analyzer`, `server` | **Decided: yes,** as the last phase. A library that installs a package called `core` will clash with its host. If the owner says no, phase 8 is dropped and the rest stands |
| D-8 | Decor, the map and the room context treat a floor cut as a solid today, because they test "not a dais". Is that meant? | Assumed: keep it. Phase 5 writes it down as a named flag in the feature kind table, so no build changes; changing it is content work |
| D-9 | Does [phase 4d](#phase-4d-themes-as-data-and-the-brief) get a priority in [`GOALS.md`](../GOALS.md)? Priority 0 names phases 0 to 4c only | **Decided 2026-12-22: yes,** under [Priority 0](../GOALS.md#priority-0). Step 1 (the theme brief, format 1) runs now beside phase 5; steps 2 to 8 run when phase 5 stops after its step 4, before phase 5 step 5 edits `generators/semantics.py` |

`GOALS.md` and the north-star lines in `AGENTS.md` are the owner's to edit. G-3 ("made from a
prompt or controls") becomes "made from controls".

## Target shape

Nine parts. **A part imports only parts above it in this table.** The table is the goal; the
first job of [phase 1](#phase-1-safety-nets) is a map that puts every module of `generators/`,
`analyzer/`, `ai/` and `core/` in one part, and a list of today's imports that break the rule.
That list may only get shorter.

| Part | Holds | May import |
|---|---|---|
| `model` | the plan, the spec (the IR), the vocabulary (themes, races, zone types), the edit ops | the standard library, numpy |
| `scene` | the neutral output (below) | `model` |
| `packs` | reads an asset pack from disk: models with their tags, and texture sheets as pixels | `model`, `scene` |
| `shapes` | geometry both the generator and the gate need: door openings, bridge slots, outlines, routing, model footprints | `model`, `scene` |
| `generators` | layout, content, geometry, textures as pixels, decor, Sites, vegetation: spec in, scene out | `model`, `scene`, `packs`, `shapes`, rule data |
| `validate` | the walk gate and quality checks, on a scene in memory | `model`, `scene`, `shapes` |
| `exporters.eq` | TER, ZON, EQG, DDS encoding, SQL, EQ maps, the format gate, stock-zone measurement | `model`, `scene`, `shapes`, `core` |
| `exporters.gltf` | a glTF 2.0 scene, its metadata, and the browser preview's options | `model`, `scene` |
| `app` | orchestration: draw, build, gate, redraw, versions, rebuild, edits, the SVG map. The only part that writes files | all of the above |

Known knots the map must settle, each named so the lead doesn't discover them late:

- **`core` is not only EverQuest formats.** `core/eqg.py` holds the GLB and sidecar writers
  (trimesh, PIL, numpy). They move to `exporters.gltf` and `app` in phase 3.
- **Decor placement runs the walk shell inside the build**, and reads the footprints of the
  models it places. The footprint and shell code is `shapes`, and it measures a scene model's
  mesh. After phase 4b no model comes from an install.
- **`zone_spec` imports `outline`**, which imports scipy. `model` importing without scipy is a
  phase 7 exit, not a rule from day one.
- **Texture painters return DDS bytes today.** The target is pixels out of `generators` and
  encoding in the exporter.
- `quality` is `validate`; `mapgeom` and `mapview` are `app`; `eqmap`, `sqlexport` and
  `export.py` are `exporters.eq`; `decor/room_view.py` is `app`.

Folders are not renamed until [phase 8](#phase-8-one-package-name). Until then the rule is
checked between today's folders through the map.

### The scene

Plain data, in memory, saved to a file and loaded back without regenerating.

- **Mesh**: positions, triangles, normals, two UV sets, a per-vertex colour and blend weight, a
  material index and a collision flag per triangle. **Positions are 64-bit floats.** The
  generator works in Python floats and narrows only when the TER is written; decor and Sites
  read the wider values, and a mesh read back at 32 bits moves Props
  (`ZoneBuilder.build`'s docstring). Narrowing belongs to the exporter.
- **Material**: a name, its texture images as pixel arrays, a second texture and blend mode
  when it blends, a frame list when it animates, and a small set of neutral surface hints
  (opaque, cut-out, see-through, glows). The EverQuest shader name is chosen by the EverQuest
  exporter from those hints.
- **Model** (a name, a mesh and its materials) and **Instance** (a name, a model, a position,
  yaw, pitch and roll, and scale; ladders pitch and decor rolls). Trees, Sites, ladders and
  doors are models the generator made; a prop is a model loaded from an asset pack. A model
  may have no Instance: door models are packed for the server to place.
- **Light** (named), **Volume** (water, lava, a zone line: a box and a kind), **Marker** (spawn,
  safe point, Gate, POI).
- Units and axes are the generator's own (EverQuest units, Z up). Each exporter converts.
- **Exporter hints.** Material, Model, Instance and Light each carry an `extras` dict keyed by
  exporter name. `extras["eq"]` holds what only the EverQuest archive needs and no other
  export should read: the file name as written (the ZON string table mixes upper and lower
  case by family), the order of model families, texture file names (until phase 4b a stock
  prop's carries a hash of its image), and the material's full property list and shader (`PROP_FILL`,
  `PROP_LIGHT_RGB`, `PROP_LIGHT_RADIUS`, `PROP_COLOUR`, `PROP_MATCH`, `PROP_OBJECT_PREFIX`,
  `PROP_FALLBACK`, the Boundary shader). Phase 3's slice lists every key. A neutral field is
  added only when a second exporter needs the same fact.

## How success is proven

Three nets. Phase 1 builds them, and no code moves before they exist.

### 1. The equivalence corpus

Most of this plan moves code without changing what it makes. The proof is that the bytes don't
change.

- **It extends what exists**: [`scripts/material_snapshot.py`](../scripts/material_snapshot.py),
  [`tests/test_build_order.py`](../tests/test_build_order.py) and the tests that already compare
  archives without their last four bytes. It is one script, `scripts/equiv.py`, with `record`
  and `check`.
- **It calls `plan_to_spec` and then `ZoneBuilder.build` directly**, with controls and all
  three seeds pinned. It does not call `generate_validated`, whose redraws would turn one
  flipped verdict into "everything differs".
- **It saves, per build:** a hash of every entry in the `.eqg` (entry by entry, because the
  archive footer holds the write time); the spec and the sidecar with their time fields
  removed; the walk gate's and the format gate's verdicts, as their own fields; and the build
  time.
- **The `.glb` is hashed only if it is stable.** Phase 1 builds each fast case three times. If
  the `.glb` bytes agree, they are hashed; if not, the mesh arrays and material list read back
  from it are hashed. Any other output that differs between identical runs is a bug to fix
  before recording.
- **Paths beyond a fresh build.** The fast list also holds one partial rebuild (decor only,
  from saved stages) and one replayed edit. The full list adds two `generate_validated` runs,
  an SQL export and the map files.
- **The phase 2 seeds are in it.** The three builds the owner loads in the client
  ([phase 2](#phase-2-prove-the-everquest-export)) are full-list cases, taken as given.
- **Two lists, sized by measurement.** Phase 1 times every candidate build. **Fast** is the
  largest set that runs in 5 minutes in one process: it must hold a dungeon, a rough-walled
  dungeon, a multi-Level dungeon, a city, a wilderness and an outdoor dungeon, shrinking room
  counts to fit. **Full** is about 30 builds across zone types, wall styles, verticality,
  tints, Districts and both layout engines. Until phase 4b a third of them are also built
  without `EQ_PATH`; after it no build reads an install and those twins go.
- **When each runs.** Fast: before every move commit, on the branch, like the quick tier (it
  needs no heavy lock at that size). Full: under the heavy lock, once at each phase's close and
  before any old path is deleted.
- **What it does not prove.** Code no corpus build reaches, the browser's Pyodide path, and the
  real client. The gate tier, the Pages smoke and [phase 2](#phase-2-prove-the-everquest-export)
  cover those.
- The hashes are recorded and checked on the lead's machine. CI does not compare them unless a
  phase 1 measurement shows they match on the CI runner.

### 2. Two kinds of commit

- A **move** commit relocates or re-wires code. `equiv.py check --fast` passes with no
  re-record. Its message starts `Move:`.
- A **behaviour** commit changes output on purpose. It re-records, and its message says which
  builds changed and why. Its message starts `Behaviour:`.
- No commit is both. If a move can't keep the bytes, split it: first a behaviour commit that
  makes the change in the old place, then the move.
- **A check enforces it.** A tracked script (`scripts/check_commits.py`) rejects a commit that
  changes anything under `tests/fixtures/equiv/` unless its message starts `Behaviour:`. It
  runs two ways: as a git hook that a tracked installer sets up in each checkout (this
  checkout has no git hooks installed today), and over the whole merged range in the lead's
  batch, because a hook can be skipped.
- **A behaviour commit that moves rooms re-points the looks.** A change to layout output moves
  the rooms every open look names by id and seed ([`LESSONS.md`](LESSONS.md), "A layout change
  moves every open look's rooms"). Such a commit lists the looks it re-pointed. This plan aims
  to make none.

### 3. Checks that run on push

- The quick test tier on a runner with no EverQuest install.
- The import checker against the part map, with its shrinking list of known violations.
- `ruff`, started from a recorded baseline so the first run is not noise, and a type checker on
  `core` and on new code in `scene` only.
- The Pages build and its smoke test, which already run. The page runs this Python in the
  browser under Pyodide through `server/browser.py`, with the folder list in
  [`scripts/build_pages.py`](../scripts/build_pages.py) (`PY_DIRS`) and a fixed package list in
  `web/src/browser/worker.ts`. Any commit that moves a folder or a module the page loads
  updates those in the same commit. No runtime dependency is added that Pyodide lacks.

### Speed

Phase 1 records the fast list's total build time. A phase stops ([rule 6](#rules-for-the-whole-plan))
if that time rises more than 15% over the recorded figure and the cause isn't found and fixed.

## Rules for the whole plan

1. **Move, don't rewrite.** Code is relocated first and improved later, in separate commits.
2. **One hot file at a time.** While a phase is splitting `geometry.py` or `layout.py`, no
   other branch edits that file. The slice's `requirements.md` says so, and the owner tells the
   other sessions (liquids, the rules format) before the phase opens.
3. **No new features** in a phase's files until the phase closes.
4. **The old path stays until the new one is proven,** and is deleted in its own commit, so the
   deletion can be reverted alone.
5. **One merge per step, and that is the unit of rollback.** Each numbered step of a phase
   lands on master as one merge commit; undoing it is `git revert -m 1` of that merge, which
   leaves other phases' commits alone. Tags `rearch-phase-<n>-start` and `-done` mark the
   phases; they are not what a rollback resets to.
6. **Names that tests and scripts import stay importable during a split.** 44 private names
   from `generators.geometry` and 7 from `generators.layout` are imported by tests, and six
   scripts import these modules. The old module re-exports what moved; the re-exports go in one
   named commit at the phase's end, with the test imports rewritten in that commit. `layout.py`
   and `geometry.py` import each other's names, so neither split removes its re-exports while
   the other is open.
7. **A phase is a set of slices** under P-9 Engineering, in card format, each with a `Serves:`
   line naming the D-5 priority. Trackers stay single-writer. Branches stop at the quick tier
   plus the fast list; the lead's batch runs the gate tier, the full tier and the full list.
8. **Stop and report** when: a move can't keep the bytes after one split; a phase reaches twice
   its expected size (each slice states its expected count of merges when it opens, so twice
   is countable); the speed guard trips; the client proof in phase 2 fails; or the owner's
   answers to D-1 to D-7 change what a later phase is for.

## Phases

Sizes are relative: S is a slice of a few tasks, L is several slices.

| Phase | What | Size | Needs |
|---|---|---|---|
| 0 | Owner decisions, goals, branches settled | S (owner and lead) | nothing |
| 1 | Safety nets | M | 0 |
| 2 | Prove the EverQuest export | S plus a client session | 0 |
| 3 | The scene at the build's edge; exporters; glTF | L | 1 |
| 4 | Remove the prompt layer | S | 1 |
| 4b | Props from asset packs; stock props removed | M | 3, 4 |
| 4c | Texture sheets from packs | S | 4, 4b step 1 |
| 4d | Themes as data; the brief an art tool reads | M | 4c |
| 5 | Split `MeshBuilder`; connector parts and feature kinds | L | 3 |
| 6 | Split `LayoutGenerator` | L | 1 |
| 7 | Installable, versioned, orchestration out of the server | M | 3, 4 |
| 8 | One package name | M | 5, 6, 7 |
| 9 | Content work resumes | — | 3 |

Side by side: phase 2 with anything. Phase 4 with phase 3 steps 1 to 4 only: both phases edit
`server/app.py` and `web/src` (prompt and edit routes against preview and sidecar routes), so
phase 4 owns those files first and merges before phase 3 step 5 starts. Phase 6 with phases 3
and 5: it edits `layout.py` and its callers, and the two files' imports of each other keep
working through the re-exports (rule 6). Content work that edits `geometry.py` or `layout.py`
waits for that file's split.

**Phase 6 freezes the owner's current Priority 1.** Graph-level layout work lives in
`layout.py`, which that phase holds for a large stretch. The owner should place phase 6
against that work knowingly: before it, after it, or not at all.

**The first stopping point is the end of phase 4c.** By then the project has a neutral output,
a glTF export, an in-memory gate, no prompt layer and no EverQuest art in its builds. Every
build is byte-identical to today through phases 3 and 4; phase 4b changes decor on purpose,
once; phase 4c changes nothing unless a pack with sheets is given.
Phase 4d and phases 5 to 8 are maintainability; the owner can reorder them against content work.
Phase 4d is best placed before phase 5: it is smaller, it changes no build, and it takes look
data out of the code that phase 5 splits.

### Phase 0: decisions and branches

- The owner answers D-1 to D-7 and edits `GOALS.md`.
- The lead lists every live branch and worktree (`git worktree list` showed 8 and `git branch`
  22 at the time of writing, plus `origin/agent/s419-painted-lava`) and marks each
  **merge first** or **abandon**. Nothing that edits `geometry.py`, `layout.py`, `builder.py`
  or `pipeline.py` stays in flight across the start of phase 3, 5 or 6.
- The lead closes the open slices that exist only for prompt words as dropped, and stops
  opening look-and-feel slices (D-6).

Done when: `GOALS.md` names the new priority; the branch list is in the phase's slice with
each branch's fate; `git worktree list` shows only the main checkout and branches marked
merge-first with an owner.

### Phase 1: safety nets

1. The part map: a data file naming the part of every module, and the import checker that
   reads it. Record today's violations.
2. `scripts/equiv.py` as [above](#1-the-equivalence-corpus): time the candidates, run the
   three-times stability check, fix or exclude what isn't stable, choose the lists, record.
3. The commit hook for `Behaviour:`.
4. Measure and write down, per zone type, the first-attempt gate pass rate and the generate
   time over 50 fresh seeds. The last such numbers are from 2026-11-27.
5. A workflow that runs the quick tier with no `EQ_PATH`. List the tests that skip there. No
   new tests are written for this; each skipped test is left as needing the install, or is fed
   a small committed fixture where one already exists.
6. `ruff` with a baseline; the type checker on `core`.

Done when: `python scripts/equiv.py check --fast` passes twice in a row and reports its time;
the import checker exits non-zero on a branch with one added violation; the new workflow is
green on master; the pass-rate table is in the slice's archive.

### Phase 2: prove the EverQuest export

Only if D-1 is yes. It needs nothing from phase 1 and can start at once. The refactor needs a
known-good baseline in the real client, and there is one recorded load so far (two outdoor
dungeons, 2026-11-28).

- The lead exports a dungeon, a city and a build with doors (the door the generator makes
  itself, not a stock one, which phase 4b removes), at seeds that go into the corpus.
  The owner loads them in the RoF2 client: a `Type: human` task, which blocks nothing else.
- [`analyzer/rof2check.py`](../analyzer/rof2check.py) gains a stock comparison: the ZON
  version, the TER version and the DDS pixel format must be ones stock RoF2 files use. A ZON
  written as version 2 passed this gate once and the client hid every object
  ([`LESSONS.md`](LESSONS.md)).

Done when: the owner's result is recorded for each of the three, with the corpus case each
came from; every failure is a fix task or an open item; `check_eqg` fails a ZON written as
version 2 in a test.

### Phase 3: the scene at the build's edge

No generator internals change. Stage hand-offs, the partial-rebuild check and the shell cache
keep using the `TerFile` and its bytes as they do today.

1. **Add `scene`** and a converter from what `ZoneBuilder.build` holds just before packing (the
   zone `TerFile`, the `models` dict, the placements, lights, regions, the texture images) to
   a scene.
2. **Prove the converter loses nothing**: a second converter, scene to EverQuest archive
   parts, must reproduce every `.eqg` entry byte for byte across the full corpus. This is the
   EverQuest exporter. Textures cross as pixels: every DDS written today is uncompressed
   32-bit, so decoding and re-encoding is exact; one round-trip test proves it, and the corpus's
   partial-rebuild case covers the path that reuses the parent's DDS bytes. The byte-for-byte
   bar is this phase's loss test. Once content work changes the archive on purpose, the bar
   for a move is that the parsed archive is equal.
3. **An exporter interface**: `export(scene, spec, out_dir) -> files`. `ZoneBuilder.build`
   becomes: run the stages, convert to a scene, call the exporters asked for. The spec values
   it writes back today (safe point, ladders, liquid looks, texel densities) are still written
   back in this phase; that is listed as a known wart for phase 7.
4. **The glTF exporter**, written from the scene: Y up, metres, lights as
   `KHR_lights_punctual`, a collision mesh named so Godot's stock importer makes a collider
   from it, volumes and markers as named nodes with their data in `extras`, blend weights in
   `COLOR_0`, PNG textures. Every model in the scene exports whole. Until phase 4b lands,
   models copied from an EverQuest install are left out of the glTF, not exported.
5. **The browser preview moves onto it.** The GLB and sidecar writers leave `core/eqg.py`. The
   preview keeps its own options (lit lava, water alpha, the blend and frame `extras` the
   viewer reads). The preview's bytes will change here once: a `Behaviour:` commit, checked by
   the Pages smoke and a look at the viewer.
6. **The walk gate reads the scene**: the zone mesh and the placed models' meshes and
   transforms come from it, not from re-reading the `.eqg` and ZON. Today the gate judges
   32-bit positions read back from the archive, and its surface feeds the map files. So the
   gate reads scene positions **narrowed to 32 bits**: it judges what ships, and its verdicts
   and the map files across the full corpus must not change. Judging at full width would be
   its own `Behaviour:` commit. The shell cache still keys on TER bytes; the build passes them
   in. Reading the archive stays as a check in the EverQuest exporter's tests.

Done when: the full corpus passes with the `.eqg` entries unchanged since phase 1; the gate
verdicts are unchanged; an exported dungeon passes the Khronos glTF validator (a development
tool, not a dependency) and opens in Godot with collision, recorded as a `Type: human` look;
`grep -n "PfsArchive\|from_file\|eqg_path" analyzer/traverse.py generators/pipeline.py` finds
nothing on the gate's path; and the part map names `bowl_report` and `outdoor_dungeon_report`
(which take a `TerFile` today, in `generators/wilderness/build.py` and
`generators/outdoor_dungeon.py`) as gate code that reads the scene.

### Phase 4: remove the prompt layer

- Delete `ai/rule_planner.py`, `ai/llm_planner.py`, `ai/planner.py`, `ai/llm_edits.py` and the
  text interpreter in `ai/edits.py` (`RuleEditInterpreter`); remove prompt mode from the
  server, the page and the CLI.
- What breaks when they go, to fix in the same slice: `ai/__init__.py` imports `.planner` and
  must keep exporting `ZonePlan` and `plan_to_spec`; `server/app.py` uses `make_plan`,
  `get_planner` and `get_edit_interpreter`; the edit route's `text` field goes, which is an
  API change the page's `web/src/feedback.ts` must follow; `scripts/generate_profile.py`
  imports `RulePlanner`; about 45 test files name the planners.
- **Nothing else moves.** `ai/schema.py`, `ai/expand.py` (`plan_to_spec`, the generator's front
  door) and the edit ops stay where they are; 174 test files and about 20 scripts import
  `ai.*`. The folder gets its new name in phase 8 with everything else.
- [`generators/wilderness/biome_resolve.py`](../generators/wilderness/biome_resolve.py) calls
  `ai.planner.make_plan`, and `plan_to_spec` calls it. First find out what a controls request
  feeds it. If a controls-only path gives the same wilderness as today, it is a move; if not,
  it is a `Behaviour:` commit for the wilderness cases.
- D-2 is decided: remove the AI texture provider (`generators/textures/ai.py`, its branches in
  `generators/textures/factory.py`'s `get_provider`, and the `prefer_ai` argument) and the
  `openai`, `anthropic` and `requests` requirements (`requests` is used only there). The corpus
  never uses the AI provider, so this changes no recorded build.
- Tests that test prompt words are deleted. Tests that used a prompt only to get a plan switch
  to controls.

Done when: the four files are gone;
`grep -rnE "ai\.planner|ai\.rule_planner|ai\.llm_|get_edit_interpreter|RuleEditInterpreter"`
over the code, tests and scripts finds nothing; the full corpus passes (apart from a named wilderness behaviour
commit, if the investigation needed one); the Pages smoke passes.

### Phase 4b: props from asset packs

D-4 is decided: no prop comes from an EverQuest install. This phase is a new feature and a
removal, so it changes output on purpose; it is the one planned re-record of the corpus. It
edits `builder.py`, `server/app.py` and `web/src`, so it starts only when all of phase 3 and
phase 4 have merged.

1. **The pack format.** A pack is a folder: a manifest and glTF model files. The manifest
   names the pack, its source, its author and its licence, and says whether the pack may be
   committed to the repo. A catalogue model today carries much more than tags, and placement
   reads it ([`generators/decor/catalogue.py`](../generators/decor/catalogue.py), `Tags` and
   `Model`). Each fact gets one new home:
   - **The manifest supplies, per model:** the file; the tags (category, kind, Mount, what it
     suits, collision, condition); its `set`, kept as a free tag a pack may use for a culture
     or style of its own; which side faces a wall and which is its front; whether it hangs or
     stands as a column; the scale to generator units.
   - **The loader measures:** width, depth, height, how far it reaches below its origin, how
     solid it is, whether it can be walked into, and its outline.
   - **Rule data supplies named defaults** for what the catalogue observed in stock zones
     (usual scale, gap to a wall, what sits over or under what). That per-zone evidence goes
     with the catalogue.
2. **A pack check** (`scripts/check_pack.py`). It **fails** on what the tool can't handle: no
   licence or source; a model with no tags; a skinned or animated model; Draco, meshopt or
   KTX2 data (the loader is pure Python in the browser); a texture over the size cap (the
   EverQuest export writes uncompressed 32-bit DDS, so a 2048-pixel texture is 16 MB in the
   archive and in the page's memory); a name the EverQuest export can't write. It **warns**
   over the triangle budget. The cap and budget live in rule data.
3. **The loader** (`packs`): glTF to a scene model. It bakes the file's node transforms into
   the mesh, converts glTF's Y-up metres to generator units, and takes only the base colour
   texture of a material. It runs in the browser page too, on what Pyodide already loads
   (trimesh is in the page's package list).
4. **A fixture pack**, committed, made by a script: one plain model for every kind and Mount
   that `rules/decor/rooms.toml` and `rules/decor/layers/` ask for, spread over at least two
   sets. It has no licence question, and it keeps the whole of decor placement running in the
   corpus and in CI on a machine with no install and no real packs.
5. **Decor switches to packs** (a `Behaviour:` commit). The decor recipes keep choosing by
   tag. `rules/decor/tags.toml` is not a vocabulary: it is review lines keyed by stock model,
   and goes with the catalogue. `rules/decor/sets.toml` names EverQuest cultures; it is
   rewritten for the sets the packs declare. Until the scene reaches the decor stage (phase
   5), a pack model is turned into the builder's own model type, so phase 3's EverQuest
   exporter must offer scene model to `TerFile` object, not only to bytes.
6. **The removal** (its own commits, after step 5 is proven):
   - the stock importer ([`generators/decor/stock.py`](https://github.com/findar/eq_s3d/blob/caa17cca/generators/decor/stock.py)), the
     catalogue reader's stock half ([`generators/decor/catalogue.py`](../generators/decor/catalogue.py)),
     `rules/decor/catalogue.json` and `rules/decor/tags.toml`;
   - the stock door lookup in [`generators/doors.py`](../generators/doors.py) and
     `rules/doors/catalogue.json`. **First move `Pick`, `HALF_TURN` and the door-row naming**
     out of `doors.py`: the generated door ([`generators/door_model.py`](../generators/door_model.py))
     and [`generators/sqlexport.py`](../generators/sqlexport.py) import them. The generated
     door and `rules/doors/themes.toml`, if the generated door reads it, stay;
   - scripts: [`scripts/prop_catalogue.py`](https://github.com/findar/eq_s3d/blob/caa17cca/scripts/prop_catalogue.py), `scripts/decor_room.py`,
     `scripts/door_survey.py`, and the stock paths in `scripts/stage.py` and
     `scripts/topology_rules.py`;
   - the install's use for props in `builder.py`, the room view, `server/app.py`, and the
     page (`web/src/roomview.ts`, `exportrow.ts`, `main.ts`, `scene.ts`).
   `EQ_PATH` stays for two things only: the guard that refuses to write into the install
   (`server/app.py`, `main.py`), and the offline stock-zone tools (`analyzer/inspect.py`,
   `analyzer/style_builder.py`, `analyzer/zonelist.py`).
7. **The corpus is re-recorded once**, and its without-`EQ_PATH` twins are dropped. The open
   looks that judge stock decor are void; the lead drops them from the look list (D-6).
8. About 42 test files import the stock importer, catalogue or doors modules. Tests of
   placement switch to the fixture pack and then run everywhere; tests of the importer and the
   catalogue are deleted.

Vegetation, Sites and ladders need nothing: the generator already makes those models itself.

What the owner brings, and what to watch:

- **The licence must allow shipping the models inside what the tool makes.** An exported
  `.glb` or `.eqg` contains the pack's models. A licence that allows use in a game but forbids
  passing the raw assets on (many store licences) does not cover a glTF export handed to
  someone else. CC0 and CC-BY packs are safe; the manifest records which.
- **A pack that may not be redistributed stays out of the repo**, in a local packs folder the
  tool is pointed at. Builds that use it are not reproducible by anyone else; the corpus and CI
  use only the fixture pack.
- **Credit** follows the repo's rule for third-party work: a `SOURCE.md` in the pack and a row
  in [`CREDITS.md`](../CREDITS.md).
- **Look.** Packs from different authors rarely match each other or the low-polygon,
  small-texture look the EverQuest export aims for. Whether a pack reads right is a look, and
  it belongs to content work.
- **Tagging is the real cost.** Each model needs its manifest entry before decor can place
  it. The stock catalogue had 4,651 tagged models; a first pack will have tens. A recipe line
  that asks for a kind no pack has drops, as it does today, and rooms are sparser until the
  packs grow.
- **Decor "at stock density" ends.** The measures of how stock zones place props go with the
  catalogue. Density and spacing are then tuned by eye against the named defaults.

Done when: `python scripts/check_pack.py` passes the fixture pack and fails a copy with its
licence removed; a named command (`python scripts/check_pack.py --recipes`) reports that no
recipe line in `rooms.toml` or `layers/` drops for want of a model on the fixture pack;
`grep -rn "eq_path_from_env\|Importer\|NotImportable" generators server main.py` finds
nothing; the quick tier on the runner with no install skips no decor test; an exported
dungeon's glTF holds its props as meshes; the full corpus passes after its one re-record; the
Pages smoke passes.

### Phase 4c: texture sheets from packs

Texture art will arrive as sheets, sourced or commissioned, in the same packs as props. The
generator already says what art it can take: [`styles/texture_sheet.json`](../styles/texture_sheet.json)
names every kind of texture a build draws as a slot (its layout, how it repeats, the tile
size), and `python scripts/texture_brief.py --theme <theme>` writes the brief an artist works
from. What is missing is the way back in: nothing reads art from disk except one hard-coded
folder (`LIBRARY_DIR` and the stem tables in [`generators/textures/library.py`](../generators/textures/library.py)).

1. **Sheets in the pack format.** A pack's manifest lists texture images, each with the slot
   it fills and the material names it is for, in the brief's own names. The same licence and
   source fields cover them.
2. **The pack check learns slots**: an image must fit its slot's layout and tile size from the
   texture sheet, be a power of two, and be under the size cap. A sheet that doesn't fit its
   slot fails; the texture sheet stays whole ([`AGENTS.md`](../AGENTS.md), "Architecture
   conventions").
3. **A pack provider.** For a material a loaded pack covers, the pack's image is used; for
   any other, the build draws what it draws today. Provider choice in
   [`generators/textures/factory.py`](../generators/textures/factory.py) is an if-chain on the
   environment and the name; the pack provider goes first in it. Providers return pixels from
   here on, and the EverQuest exporter encodes them (the target shape's rule); a provider that
   still returns DDS bytes is decoded at the edge until phase 5.
4. **The existing library becomes the first pack** (a `Move:` commit). The Kenney folder and
   its stem tables are re-expressed as a pack manifest read by the pack provider. Every corpus
   build that used the library must come out byte for byte the same; that is the proof the
   pack provider works, with no new test.
5. A blend's second texture, an animated liquid's frames and a material's variants (worn,
   ruined) are each just more images in a sheet; the manifest names which is which. Edge
   layers and state as its own axis are content work (phase 9), built on this.

With no pack that carries sheets, every build is unchanged, so the corpus is not re-recorded.
A build that uses a local, uncommitted pack is not reproducible by anyone else, as with props.

Done when: the full corpus passes with no re-record after step 4;
`grep -n "LIBRARY_DIR\|kenney" generators/textures/*.py` finds no hard-coded folder or stem
table; `python scripts/check_pack.py` fails a sheet whose image is the wrong size for its slot;
a build pointed at a pack with one replaced wall texture shows it in the `.glb` and the `.eqg`
(a test, not a look); the Pages smoke passes.

### Phase 4d: themes as data, and the brief

The goal is that the look of a zone can change without touching the code that builds it: a
new theme is one new file, and a tool outside this project can read what art a theme needs
and make a pack for it. Read on 2026-12-21, the code is not there yet:

- **A theme is not one thing.** The 12 names are a Python list (`VALID_DUNGEON_THEMES` in
  [`ai/schema.py`](../ai/schema.py)). A theme's name is written in quotes on 75 lines of 12
  files under `generators/` (22 in `semantics.py`, 18 in `districts.py`, 13 in
  `liquid_looks.py`, 11 in `ladder.py`), and eight files under `rules/` are keyed by it.
- **Colours are code.** `_THEME_PALETTES`, `_TINT_PALETTES`, `_DISTRICT_PALETTES` and
  `PURPOSE_PALETTES` in [`generators/semantics.py`](../generators/semantics.py) give a base
  colour and a few words for a floor and a wall, and nothing else.
- **Some behaviour hides behind a name:** `ISLAND_THEMES` and the cave's warm light in
  `semantics.py`, `LAVA_THEMES` in `wilderness/matrix.py`, `WATER_BY_THEME` and
  `SLIME_BY_THEME` in `liquid_looks.py`.
- **Half a brief exists.** `python scripts/texture_brief.py --theme <theme>` writes
  `brief.md`, `slots.json`, a `pack.toml` to fill in, a template picture per material and a
  check script. It says nothing of props, and the style of the art is prose
  ([`PROP_STYLE.md`](PROP_STYLE.md)).

**Three layers.** Where a setting belongs follows one question: can changing it move a vertex?

| Layer | Holds | Where it lives |
|---|---|---|
| Surface look | colours, texture patterns, light colour, which model a prop is | data and packs; this phase |
| Shape look | wall style, ceiling form, stair and pillar forms, sizes by race | data picks and tunes; code builds; the walk gate judges ([phase 5](#phase-5-split-meshbuilder)) |
| Structure | the room graph, layout, heights, links | code |

A shape is never described in data: that would need a language for shapes, and a low-polygon
style doesn't repay one.

**Steps.** Each is one merge. Every commit is a `Move:` unless it says otherwise.

1. **The theme brief, format 1.** One command writes one folder for a theme. It holds what
   the texture brief writes today, and adds `brief.json` (a `format` number, the theme's
   colours and words as the code has them, the art style) and `props.json` (each kind of prop
   the theme's decor rules ask for: category, kind, mount, and the size and triangle limits
   from [`rules/packs.toml`](../rules/packs.toml)). The art style moves from prose to a data
   file, `styles/art_style.json`. The format is written down in `docs/BRIEF_FORMAT.md`, and
   one brief is committed as a fixture. This step gathers from the code as it is and moves
   nothing, so no build changes.
2. **The "add one theme" test, written before the work.** It puts one made-up theme file in a
   temporary folder, points the theme loader there, and builds a zone with it. It is marked as
   expected to fail until step 6. What it takes to pass is this phase's list of work.
3. **One file per theme,** `rules/themes/<name>.toml`, read by one loader. It holds the
   colours by role, the words, the recipe rows for its surfaces (from
   [`styles/texture_recipes.json`](../styles/texture_recipes.json)) and its flags. The four
   palette tables leave `semantics.py`; the values don't change. Roles the code doesn't read
   yet (ceiling, trim, accent, metal, light) may be listed for the brief, and are read by
   content work later.
4. **A name test becomes a flag.** `ISLAND_THEMES` becomes `islands = true` in the theme's
   file, `LAVA_THEMES` a `lava` flag, the liquid looks a table in the file, and so on for each
   place code asks which theme it is. After this step code asks what a theme has.
5. **The tables keyed by theme stay where they are** (doors, topology, decor rooms, lights,
   room purposes, scales): each belongs to its own reader. Each gets a default row, so a theme
   with no row of its own still builds. A default that no shipped theme reads changes no
   build. A check lists the themes that lean on a default.
6. **The list comes from the folder.** `VALID_DUNGEON_THEMES` is built from `rules/themes/`.
   The order of that list is part of a build's bytes wherever a draw picks by position, so
   each file carries its place. The web page's list comes from the same source. The test from
   step 2 loses its mark.
7. **Checks that keep it true.** The part check fails on a theme's name in quotes under
   `generators/` outside the loader. A test proves every theme has every colour role and every
   surface. A test builds one seed twice, with and without a pack that carries texture sheets,
   and compares the world mesh: positions and triangles must be the same. If they are not,
   that is a finding to report, not a test to loosen.
8. **The brief reads the theme files.** The fixture from step 1 must come out the same; that
   is the proof, with no new test.

**Added to step 1 (2026-12-22):** the brief also writes each material's plain picture
(`layouts/`) and each slot's own words (`words` in `slots.json`), so an art tool reads the folder
and nothing else ([step 472](pillars/P-9-engineering/slices/S-472-brief-layouts/tasks.md)).
It runs now, as step 1 did, and moves nothing.

**After step 8 (the owner, 2026-12-22):** the first four steps of the
[builders and history proposal](research/builders_and_history.md#what-it-needs-in-order) join
this phase, in its order: the look at three stock zones, the group file's format with one
group nothing reads, intents, words and lore in the theme file, and the brief joining them
for each slot. None changes a build. They are not part of this phase's "Done when" below, and
the proposal's later steps stay a proposal until its experiment passes.

**Held while it runs:** `generators/semantics.py`, `generators/districts.py`,
`generators/liquid_looks.py`, `generators/ladder.py`, `ai/schema.py`,
`styles/texture_recipes.json`. It also edits one line each in `geometry.py` and `layout.py`;
if phase 5 or 6 holds those, the edits go through that phase. Another session has been
changing the format of `rules/`; the lead checks its state before step 3.

**Stop points:** after step 1 (the brief works, nothing moved), after step 4, or after step 8.

Done when: `python scripts/equiv.py check` passes with no re-record over the whole phase;
`python scripts/check_commits.py` is clean over its range; the "add one theme" test passes
with no mark; `python scripts/check_parts.py` finds no theme name under `generators/`; the
mesh comparison test passes; the brief fixture is unchanged between step 1 and step 8.

**Stop point reached (2026-12-24).** The phase reached its stop point after step 8, at master
`54aec35e`: its "Done when" was run there by a fresh session and held
([step 486's archive](pillars/P-9-engineering/slices/S-486-brief-theme-files/archive.md)). Its
held files are let go. The four steps added after step 8 are not opened, and phase 5 picks up
at its step 5; the lead opens either by priority.

### Phase 5: split `MeshBuilder`

The goal is that changing how one kind of passage or room piece is built means editing one
small module, and adding one means adding a module and a line of data. Two traces of the code
(2026-12-21) set what that can and can't mean here.

**How passages and rooms are really made.**

- **A passage is a body plus modifiers, not one kind.** The body sits on the leg that carries
  the rise: ramp, stepped, a planned stair, a bridge leg, a ladder leg. Modifiers stack on
  it: per leg (rough, winding, a seam that splits a leg into two looks), per end (a frame or
  breach opening, a cave mouth, a drop's sill, a hidden wall) and between two passages (a
  junction). A rough stepped corridor with a breach is ordinary.
- **A planned stair's shape is worked out, not stored.** Straight, switchback, tower, spiral,
  pit and dug ramp come from fit tests and a hash of the route in `_layout_stair`, with an
  ordered fallback between them. Layout, the builder and the walk gate all call that one
  planner, so they always agree. That is a stated invariant ([`LESSONS.md`](LESSONS.md); P-2
  Traversable's design), and it stays.
- **One funnel on purpose.** `_emit_route` puts the whole rise on one leg so both openings
  land flush. It stays as the one place that orders a passage's parts.
- **A room is already a composition, and most of it is data:** a box, a wall style, a shape
  template, a recipe of several features with their arrangements, liquids, and its scales. What
  is not data is what each feature kind *means*: about 30 sites in 12 files test for a dais by
  name, and the rules for how features share a room (cuts before solids, a dais gives way to a
  cut, solids keep off the spine) live in one function, `place`.
- **Some room modes have no name.** A stage and a sunken aisle are stored as a plain dais, and
  geometry tells them apart by probing past their ends.

So the phase does not add a stored `kind` to a corridor, and does not make each kind a set of
free-standing functions. It gives each part its own module behind the orchestrators that
exist, and makes what a kind means a row in a table.

1. **Moves by family.** One module per feature family, as plain functions that take the
   builder and a piece of the spec: rooms and walls; corridors and winding; stairs and
   spirals; pits and wells; bridges and rails; breaches and doors. One family per task, each a
   move commit, fewest callers first. `geometry.py` re-exports what moved (rule 6).
2. **Shared geometry goes to `shapes`:** the helpers the walk gate imports by private name
   (`_bridge_slots`, `_door_openings`), the planners other parts call as if they were a
   library (`stair_layout`, `bridge_layout`, `_waypoint_zs`, `_leg_ends`), and **one
   classifier** for a passage's worked-out shape, made from `builder.stair_shape` and
   `builder.connector_record`. The sidecar, maps, edits and the gate take the label from
   there as each is next touched; corridor flags are read at 227 sites today.
3. **An explicit build context** (move commits). The values `add_corridor` stashes on the
   builder and clears afterwards (`_opening`, `_doors`, `_mouths`, `_mouths_done`,
   `_shaft_wall`, `_cuts`), and the ones a room leaves for its corridors (`_reveals`,
   `_plane_runs`, `_breach_rims`), become one context object passed to what reads them.
4. **Passage bodies and modifiers as modules** (move commits). Each body and each modifier is
   a module with one build function that takes the context, as
   [`generators/ladders.py`](../generators/ladders.py) and
   [`generators/shafts.py`](../generators/shafts.py) already do. `_emit_route` keeps the
   order, the carry-leg rule, the bend squares and the door run-outs. The passes that run
   after each corridor work on the run of polygons it just added, and several rewrite that
   run, so every part must emit in today's order; the corpus pins it.
5. **Feature kinds as a table** in [`generators/room_features.py`](../generators/room_features.py).
   Each kind declares what the scattered tests ask today: is it solid, can it be walked on, is
   it a cut, does it lift the room's ceiling, its map colour, how decor treats it (D-8). Each
   kind registers its placer and its mesh function, and an assert at import fails if a kind
   lacks either, as [`generators/backends.py`](../generators/backends.py) does for zone types.
   The name tests (`== "dais"`, `!= "dais"`, a height's sign) are replaced by the flags.
   Where a flag gives today's answer it is a move commit.
6. **A feature's form is stored.** `Feature` gains `form` (dais, stage, aisle side), set where
   placement already knows it, and geometry reads it in place of probing. The saved spec gains
   a field, so the corpus's spec hashes change while no archive entry does: one `Behaviour:`
   commit that says so.
7. **`place` stays the orchestrator.** It keeps the cross-kind rules and the order of every
   random draw, and calls the registered placers. Draw order and count do not change; giving
   each kind its own stream would be cleaner and would re-record every room fixture, so it is
   not done.
8. **Then** the builder's storage switches from `core.ter` types to scene types, dungeons
   first, and the same for the terrain path's vertex and polygon lists
   ([`generators/wilderness/build.py`](../generators/wilderness/build.py),
   `generators/field/terrain.py`, [`generators/outdoor_dungeon.py`](../generators/outdoor_dungeon.py)).
9. **Then the stage hand-offs.** Sites, vegetation and decor take a scene mesh in place of a
   `TerFile`. **Partial rebuild stays as it is.** Its saved stages are the parent version's
   `.eqg` (its TER bytes and DDS entries, [`generators/rebuild.py`](../generators/rebuild.py)),
   and its staleness check and the shell cache key hash those TER bytes. That check moves
   into the EverQuest exporter and keeps comparing exported TER bytes; nothing on disk
   changes and no saved version stops working. A build with no EverQuest export therefore has
   no partial rebuild. Saving a scene file per version, so a rebuild needs no archive, is not
   in this plan.

Each numbered step is its own slice with its own merge. The phase holds `geometry.py`,
`room_layouts.py` and `room_features.py`. Steps 1 to 7 make the code editable a piece at a
time; steps 8 and 9 are where EverQuest types leave the generator. The owner can stop after
step 2, 4 or 7 with nothing half-done.

What this buys, and what it doesn't. A new stair shape is already a three-file change and
stays one. A new feature or mode (10 to 26 files today, most of them name tests) becomes a
table row, a placer, a mesh function and recipe data. A new passage that is a new idea for the
graph (a bridge, a water column: 5 to 14 files, most outside geometry) stays a change to
layout, the gate and the maps; hooks for those per passage part are a redesign of layout and
the gate, and are not in this plan.

Done when: an AST check finds no feature-family method on `MeshBuilder` and no per-corridor
attribute set on it (the check names what may stay); `grep -rnE '[!=]= *"dais"|[!=]= *DAIS'`
over `generators` and `analyzer` finds only `room_features.py` and the dais's own placer and
mesh modules; the kind table's completeness assert has a test that fails with a kind missing
its mesh function; the import checker's count of `generators` importing `core.ter` is zero
outside the modules the map assigns to `exporters.eq`; the full corpus passes, with the one
spec-field re-record named; the gate tier passes.

### Phase 6: split `LayoutGenerator`

Same method, on `layout.py`.

1. Make the shared state explicit: one layout-state object (rooms, edges, Levels, places) that
   the passes take and return.
2. One module per pass: placing and separating; conflict resolution; elevation and stairs;
   drops; entries; Districts and intruders; Gates. `layout.py` re-exports what moved.

Breaking up the long functions themselves (`_resolve_conflicts`, 679 lines; `_layout_pass`,
497) is not part of this plan. They move whole; whoever next changes one splits it then.

Done when: an AST check finds on `LayoutGenerator` only the methods the check allows (set-up
and the top-level `generate`); no pass module imports another pass module's private names; the
full corpus passes with no re-record.

### Phase 7: installable, versioned, and out of the server

[Step 491](pillars/P-9-engineering/slices/S-491-first-install/archive.md) did its first piece ahead of
its turn, for [the first release](../GOALS.md#first-release): `pyproject.toml` with today's package
names, an `eq-s3d` command, and a check on GitHub that an installed copy builds what the checkout
builds. The data is still found by its old lookups from the repository's root, so the resource helper
and everything below it are still to do.

- `pyproject.toml` with **today's package names**, Python 3.12 or later stated (the pinned numpy and
  scipy need it), and runtime, server and test requirements split. Rule data (`rules/`, `styles/`, the shipped part of
  `assets/`) is found through one resource helper in place of the 45 repo-root lookups. The
  helper keeps today's repo-relative paths as its keys, because the browser stores saved rule
  edits under them (`server/browser_edits.py`).
- The spec gets `schema_version` and a migration step per version. A file with no version is
  version 0 and loads as today. Unknown keys are rejected at every level. `wilderness` and
  `layout` get typed payloads. An unknown zone type becomes an error: a `Behaviour:` commit.
- **Saved versions under `output/`:** a saved `spec.json` loads through the migration. A
  partial rebuild still reads the parent's `.eqg`, unchanged (phase 5 step 4).
- `model`'s modules import without scipy.
- `ZoneBuilder.build` stops changing its input; what it wrote back is returned.
- Version numbering, locking, rebuild, edit application and `generate_validated` move out of
  `server/app.py` into the orchestration part; `generate_validated`'s 25 parameters become one
  request object; the packs folder becomes a parameter of the request. The CLI stops
  importing the server. `server/browser.py` is updated in the same commits.
- Swallowed failures are recorded in the build result where today they change output silently:
  the Delaunay fallback in `layout_engine.py`, the router exceptions in `semantics.py`, the
  painter fallback in `materials.py`.
- Module-level caches over rule files get one reset call.

Done when: `pip install .` into a clean environment, run from outside the repo with no
EverQuest install, generates a dungeon and exports glTF; every committed `.spec.json` fixture
loads; `grep -n "import server\|from server" main.py` finds nothing; the server's route tests
pass unchanged; the Pages smoke passes; the full corpus passes.

### Phase 8: one package name

Only with D-7. One scripted commit moves `core`, `generators`, `analyzer`, `ai`, `server` and
the rule data under one top-level package, laid out as the part table. It runs last so nothing
moves twice. The script also rewrites imports in tests and scripts, `PY_DIRS`, the worker's
paths, and the file paths the docs name; [`scripts/check_links.py`](../scripts/check_links.py)
must pass after it.

If the owner skipped phase 5 or 6, this phase still runs: the violations those phases would
have removed stay on the list, accepted by name.

Done when: the import checker's violation list is empty or holds only entries the owner has
accepted by name; `check_links.py` is clean; the full tier, the full corpus and the Pages smoke
pass.

### Phase 9: content work resumes

Open from the end of phase 4c, outside files a split holds. In this order: real prop packs,
tagged, and real texture sheets (the owner sources or commissions them, or an art tool makes
them from a theme's brief: see "Not in this plan"); one structured material key replacing
the name parsers, when the texture plan first adds an axis; then the rest of the texture plan
(mipmaps and DXT in the EverQuest exporter, edge layers, state as its own axis, the commission
brief); then layout work. A seed-pinned test is rewritten as a rule that holds for every seed
only when later work has to touch it anyway.

**Input for builders, occupants and history** (a proposal from 2026-12-22; nothing is opened
from it). [`docs/research/builders_and_history.md`](research/builders_and_history.md) proposes
that a zone's look come from three things written apart and joined by a build: its theme, who
built it, and a short made-up history whose events leave marks and say who holds it now. A
people that is not a race (a cult, bandits, vermin) is a group with a file of its own; race
stays the key everywhere it is today. A theme states an intent and a builder says
how its people carry it out, so no pair is written by hand. Its first four steps (a look at
stock zones, the group file's format, intents and lore in the theme file, the brief joining
them) add files and words and change no build; they fit
[phase 4d](#phase-4d-themes-as-data-and-the-brief) step 3 if the owner wants them there. The
rest changes builds on purpose, is content work, and starts with one small experiment.

**Input for DXT and mipmaps** (notes from 2026-12-21; nothing is opened from them). The parked
branch `parked/texture-dxt-mips` (`b4561447`, never merged) holds `docs/parked/texture_path_step2/`:
a numpy BC1/BC3 encoder with a full mip chain, written before the exporter split, its tests, and
two reviews. Take the encoder and its tests from it, not its wiring. The second review's call:
build around that encoder (Pillow writes no mips and scores lower), pack from the scene's pixels
in `exporters/eq` `entries`, make the format an exporter parameter rather than an environment
variable, and keep the glTF's pictures PNG. It comes in two parts:

1. **DXT with one level.** Stock ships one level in 977 of the 992 DXT textures of the ten zones
   measured. The colour fit must start from the channel with the most variance (colour pairs
   with equal sums collapse today) and be weighted by alpha, and a texture can be marked never
   to compress: painted liquids, their frames, and sparse cut-out masks.
2. **Shipped mips,** only after a client look shows whether RoF2 makes its own. If they ship,
   each level keeps alpha-weighted colour and a mask's coverage, and strip atlases get a cap on
   levels.

Before any default changes, `analyzer/rof2check.py` checks the header and mip count against
stock, and tests cover equal-sum colour pairs, sparse masks, non-square and tiny textures, and
the header against stock.

## Not in this plan

- A rewrite from scratch.
- Splitting [`analyzer/traverse.py`](../analyzer/traverse.py) or
  [`generators/semantics.py`](../generators/semantics.py), or breaking up long functions.
- A custom Godot import script, and Unity and Unreal importers. A glTF that validates and opens
  in Godot's stock importer is the proof; engine scripts wait for a real need.
- A type checker across the old code.
- A `kind` stored on a corridor, per-kind random streams for room placement, and a registry for
  room shells (wall styles are already data). Phase 5 says why.
- Renames for taste.
- **The art tool and the packs.** A tool that makes art (by hand, bought, or generated) is its
  own repository. It reads a brief folder ([phase 4d](#phase-4d-themes-as-data-and-the-brief))
  and writes a pack, and runs `scripts/check_pack.py` as a command; this project never imports
  it, so builds keep needing no network and no key. Packs that hold bought or licensed art
  stay out of this public repository; only the made fixture pack and art that may be passed on
  live here.

## Risks

| Risk | What guards against it |
|---|---|
| A move changes output and nobody notices | the fast list before every move commit; the hook on re-records |
| The corpus misses a case the client cares about | phase 2 ties corpus builds to a client result; the gate tier still runs in the lead's batch |
| Other work lands in a file being split | phase 0's branch list; rule 2 |
| The scene is shaped by EverQuest and fits nothing else | the glTF exporter in phase 3 is a second real consumer before anything is built on the scene |
| The scene loses something the EverQuest export needs | phase 3 step 2: the archive must come back byte for byte from the scene |
| The refactor never ends | the stopping point after phase 4c; rule 8; each phase 5 step leaves nothing half-done |
| The browser page breaks | the Pages smoke on every push; folder lists updated in the moving commit |
| Old saved versions stop loading | the version 0 migration; partial rebuild keeps reading the parent's archive |
| Another session edits a held file anyway | not enforceable by this checkout; the owner tells the other sessions, and the lead checks `git log` on the held file before each merge |
| A pack's licence doesn't cover what the tool ships | the manifest's licence field and the pack check; packs that can't be passed on stay out of the repo |
| Rooms go bare when stock props leave | the fixture pack keeps placement working; real packs are content work, and a missing kind falls back to nothing |
| Builds get slower | the 15% guard on the fast list's time |

## Review log

### Round 1 (2026-12-20): revise

Reviewer: a staff engineer who would have to execute the plan, reading the code to check it.
Six blocking findings, all accepted:

| Finding | Change |
|---|---|
| The scene had no place for models the generator makes (trees, Sites, ladders, doors) | `Model` and `Instance` added; D-4 narrowed to stock props |
| `TerFile` is the hand-off between stages and the rebuild key; the terrain path never uses `MeshBuilder` | the seam is cut at the build's edge first (phase 3); hand-offs and the rebuild key move last, as their own step (phase 5 step 4) |
| Float rounding claim was wrong: the generator works in 64-bit floats and narrows at write | scene positions are 64-bit; the proof compares every archive entry |
| The layer table contradicted the code (`core` holds the GLB writer; the gate imports generator helpers and footprints; `model` pulls in scipy) | a `shapes` part; the knots listed; a module-to-part map as phase 1's first deliverable |
| The corpus was unspecified | it calls the builder directly, records verdicts apart, hashes the `.glb` only if stable, is sized by measurement, covers a rebuild and an edit, and extends existing scripts |
| "The `ai` folder is gone" was a rename of 174 test files sold as a deletion | phase 4 deletes only the prompt files; the rename waits for phase 8 |

Major findings accepted: the old phase 4 split into phases 3 and 5 with the material key
deferred; re-exports during splits; line caps replaced by AST and import checks; branches
settled in phase 0; a hook, look re-pointing, tags and a speed guard added; saved-state and
Pyodide rules stated; the layout split before any rename. Cut on the reviewer's advice: the
Godot import script, the wide type check, line caps, breaking up the long functions.

Not accepted as written: dropping the folder rename. It stays as the last, optional phase
(D-7), because a library that installs a top-level package named `core` clashes with its host.

Corrected from the review: tests hold 422 seed literals in 125 files, and 33 "re-pinned"
comments in 9 files (an earlier count of 180 was wrong).

### Round 2 (2026-12-20): accept with changes

Same reviewer, re-reading draft 2 against the code. Six required changes, all made:

| Finding | Change |
|---|---|
| The scene could not regenerate the archive byte for byte: Instances need a name and pitch and roll, models can be unplaced, file-name case and family order matter, materials carry a property list | those fields added; a per-object `extras["eq"]` hints bag, with its keys listed; the byte bar stated as phase 3's loss test only |
| The gate would judge 64-bit positions where it judges 32-bit ones today, and its surface feeds the map files | the gate reads positions narrowed to 32 bits in phase 3; map files stay in the comparison |
| The saved-stage policy described files that don't exist: the saved stages are the parent's `.eqg` | partial rebuild keeps its check on exported TER bytes, inside the EverQuest exporter; no on-disk change |
| Phase 4's inventory and exit check were incomplete, and it shares `server/app.py` and `web/src` with phase 3 | the breakages listed; the grep fixed; phase 4 owns those files first and merges before phase 3 step 5 |
| Reverting to a start tag would discard other phases' commits | one merge per step; rollback is a revert of that merge |
| The commit hook the plan leaned on is not installed in this checkout | a tracked script, an installer, and the same check over the merged range in the lead's batch |

Also taken: the owner is told that phase 6 freezes the current Priority 1; the phase 3 exit
criterion is a grep and two named functions; the phase 2 seeds are given to the corpus; the
two splits keep their re-exports while either is open.

The reviewer withdrew "cut the rename": top-level packages named `core`, `server` and `ai`
cannot ship in a library, and last, scripted and optional is the right place for it.

Left as an owner risk, by agreement: other sessions can only be told, not stopped, from
editing a held file.

**Consensus: accepted** (confirmed by the reviewer on a third read of the changed places). The plan is executable through its first stopping point (the end of
phase 4). Phases 5 to 8 are sound as ordered and the owner's to schedule.

### Change after acceptance (2026-12-20): D-4

The owner decided that no prop comes from EverQuest; props are sourced as asset packs. That
replaced the "neutral record, box outside EverQuest" default: a new phase 4b adds the pack
format, loader and a generated fixture pack, switches decor to packs and removes the stock
import. It simplifies the rest: the build no longer reads an install, the corpus loses its
without-install twins, and the stock-prop entries leave the EverQuest hints.

The reviewer checked this change against the code (round 4: accept with changes). Six fixes,
all made: `Pick` and `HALF_TURN` move before `doors.py` loses its stock lookup; the removal
list gained the catalogue reader, `tags.toml`, four scripts and the page's files; the manifest,
the loader and rule data now cover everything placement read from the catalogue; phase 4b
needs all of phases 3 and 4; the exit checks name the install guard as staying and require
that no recipe line drops on the fixture pack; the pack check fails, not warns, on what the
tool can't load or write.

### Change after acceptance (2026-12-20): D-2 and texture sheets

The owner decided that AI textures go, and that texture art will come as sheets. Phase 4
removes the AI provider outright. A new phase 4c adds texture sheets to the pack format, a
pack provider, and turns the one hard-coded library folder into the first pack, which proves
the provider against the corpus with no change to any build. This change was not sent back
to the reviewer; its claims about `factory.py`, `library.py` and the texture sheet were read
from the code.

### Change after acceptance (2026-12-21): phase 5, parts and kinds

The owner asked whether rooms and passages could each be built by their own function, so that
editing or adding one doesn't mean editing one giant file. Two traces of the code answered:
passages combine (a body plus modifiers), a stair's shape is computed by one planner that
layout, the builder and the gate share, and room features carry a kind whose meaning is
spread over about 12 files. Phase 5 now adds an explicit build context, passage bodies and
modifiers as modules behind the existing funnel, one shared classifier, a feature kind table
with registered placers and mesh functions, and a stored feature form. It rejects a stored
corridor kind, which would break the one-plan rule. D-8 records the floor-cut question with a
default that changes no build. This change was not sent back to the reviewer; its claims come
from the two traces, which cited the code line by line.

### Change after acceptance (2026-12-21): phase 4d, themes as data

Look data was spread through the generator's code: a theme's name on 75 lines of 12 files,
its colours in Python tables, some behaviour behind a name, and no list of the props a theme
needs. That blocks two things the owner wants: adding a theme without editing code, and an
art tool in its own repository that makes a pack from what a theme asks for. Phase 4d adds a
versioned brief, one file per theme, flags in place of name tests, and three checks (add one
theme, no theme names in code, the mesh unchanged by a pack). It rules out describing shapes
in data. D-9 records that it needs a priority. This change was not sent to the reviewer; its
counts were taken from the code on the day.
