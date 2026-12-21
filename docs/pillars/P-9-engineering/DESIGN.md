# P-9 Engineering — design (living)

Checked against the code at master `c3d9b99` (2026-11-27, the commit that opened the project-docs spec). Shell and Windows gotchas are in
[lessons-learned "Environment / tooling"](../../LESSONS.md#environment--tooling-windows--powershell).

## Tests

[`pytest.ini`](../../../pytest.ini) runs `-n auto --dist worksteal`. Markers: `slow` (a build-level property, a
pipeline run, or anything 10 s or more at the timed worker count) and `gate` (a sweep of many
builds through the gate). Hypothesis profiles in [`tests/conftest.py`](../../../tests/conftest.py): default (derandomised),
`quick` (25 examples), `thorough` (5 times the default; a test with its own example budget scales it the same way, [step 95](slices/S-95-steady-tests/tasks.md)). A sweep is one test per case, so no single test runs
much past 25 s ([steps 81](slices/S-81-split-sweeps/tasks.md) and [88](slices/S-88-speed-tidy/tasks.md)).

| Tier | Command | When | Size (measured in [step 28](slices/S-28-test-speed/tasks.md)) |
|---|---|---|---|
| Quick | `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick` | every edit | ~210 s, ~3030 tests |
| Full | `python -m pytest tests/ -q` | once, alone, at a task's close | ~1320 s, ~13 GB |
| Gate | `python -m pytest tests/ -q -m gate` | after geometry, layout or gate changes | ~770 s, 702 tests |

`EQ_PATH` must point at the RoF2 install for decor and stock-survey tests. One heavy suite at a
time per machine, enforced by `scripts/heavy.py run --` (see "Agents and trackers"). Byte checks compare `.eqg` bytes without the 4-byte footer. `EQ_S3D_BUILD_LOG=<folder>` logs every test build and
`scripts/build_log_report.py` counts the repeats (2.6 % of worker time, [step 135](slices/S-135-shared-builds/tasks.md)); a new test
reuses a shared build where one fits. A `spread` test is dealt to every worker's first block
([step 141](slices/S-141-site-band-split/tasks.md)); the shaft sweep is spread the same way
([step 144](slices/S-144-shaft-test-split/tasks.md)), and shared seed by seed ([step 183](slices/S-183-shaft-sweep/tasks.md)) in pieces of five seeds ([step 195](slices/S-195-shaft-config/tasks.md)). A cost test reads interleaved CPU time, not wall time
([step 147](slices/S-147-timing-flake/tasks.md)). The rough gate's corridor continuity floods in array steps
([step 153](slices/S-153-continuity-speed/tasks.md)), and its walk surface drops pairs it can bound first
([step 157](slices/S-157-walk-surface-speed/tasks.md)). A layout's stair plans are cached per draw
([step 154](slices/S-154-judge-cost/tasks.md)), and a spiral's clearance is tested in one array pass
([step 158](slices/S-158-spiral-speed/tasks.md)). The rough gate's corridor conflicts read floor heights in array steps
([step 159](slices/S-159-conflicts-speed/tasks.md)), and its outline checks flood and test transitions in array steps
([step 163](slices/S-163-outline-speed-2/tasks.md)), numbering components and testing containment cheaply
([step 186](slices/S-186-outline-speed-3/tasks.md)), by box columns ([step 204](slices/S-204-outline-speed-4/tasks.md)), a room's faces read from centroids sorted once
([step 212](slices/S-212-room-faces/tasks.md)), all a run's rooms answered by one batched contains
([step 215](slices/S-215-batched-contains/tasks.md)), and a feature room's corners tested only at diagonal necks
([step 221](slices/S-221-feature-check/tasks.md)), its grid read by row spans ([step 230](slices/S-230-grid-contains/tasks.md)) and cleared in a body's-radius window ([step 234](slices/S-234-grid-clear/tasks.md)). An intruder's seat is clash-checked only where it would seat more
rooms ([step 162](slices/S-162-seat-speed/tasks.md)), and a room grid's wall bands and paths check only nearby cells
([step 168](slices/S-168-room-layout-speed/tasks.md)); separating rooms works out each pair's spacing once a call
([step 172](slices/S-172-separate-speed/tasks.md)); an intruder's seat grid is worked in x and y parts, its clash tests packed
([step 179](slices/S-179-seat-speed-2/tasks.md)).

Three bars loosened in the 2026-12-08 batch are back ([step 352](slices/S-352-test-bars/tasks.md)): the ground blend
lets a shared edge's vertex show two textures only where the ground quads round it hold or show three layers
(`test_every_ground_meeting_fades`; [step 358](../P-5-look-and-feel/slices/S-358-dry-dirt-edge/tasks.md) also
takes a seam on a quad whose corners show three); a library floor's wrap is judged on the art, seed-free
(`EDGE_JOINT` gone): the pack picture's wrap steps no more than its biggest row, and the varied floor's too except
where the art's own joint lies on the edge (`_art_joint`); and the room corpus keeps its 5.0 MB budget, a Spine or
reached mask that is exactly the floor's cells written once as `"floor"` (`room_context`).

A room's floor and ceiling height grids are written compactly ([step 405](slices/S-405-room-corpus-size/tasks.md),
`room_context` `VERSION` 2): a row is one string, each cell its step in hundredths from the cell above when that has
floor, else from its left, else whole; `_` is no floor and `v*n` a run. Reading a grid back gives the same array, NaNs
included, and the corpus stays text that diffs by room: 4.99 to 2.80 MB under the unchanged 5.0 MB budget.

## The re-architecture's checks

[`docs/REARCHITECTURE.md`](../../REARCHITECTURE.md) moves code without changing what it builds. Four checks prove it ([step 461](slices/S-461-safety-nets/archive.md)):

- **The corpus**, [`scripts/equiv.py`](../../../scripts/equiv.py): 57 pinned builds, each kept in `tests/fixtures/equiv/` as hashes of every archive entry, the archive itself (less its write time), the spec, the sidecar and the `.glb`, and the gates' verdicts. `check --fast` runs 38 of them in about 200 s: every zone type, both layout engines, a partial rebuild, a replayed edit, the whole pipeline and a generate through the server. `list` gives each case's reason. Hashes hold on the recording machine and on the push run.
- **The part map**, [`scripts/parts.toml`](../../../scripts/parts.toml): the part each module is in and what a part may import. [`scripts/check_parts.py`](../../../scripts/check_parts.py) fails on an import that breaks it and isn't on the recorded list, and on a folder of modules the map doesn't name.
- **The commit check**, [`scripts/check_commits.py`](../../../scripts/check_commits.py): a corpus record changes only in a `Behaviour:` commit, and a `Move:` never changes the checks it is judged by. It is a git hook (`scripts/install_hooks.py`) and a push check.
- **The push run**, [`.github/workflows/tests.yml`](../../../.github/workflows/tests.yml): the import, commit and lint checks and the quick tier, on Windows with no install and with `OPENBLAS_CORETYPE=Haswell`, so its hashes match ([LESSONS](../../LESSONS.md#environment--tooling-windows--powershell)). The lint check, [`scripts/lint.py`](../../../scripts/lint.py), is ruff everywhere and mypy on `core`, failing on new findings only.

**The scene** ([step 463](slices/S-463-scene/archive.md)). A build makes a neutral scene ([`scene/`](../../../scene)): meshes, materials, textures by name, models and their placed instances, lights, volumes and markers, in generator units and Z up, saved and loaded as a file. [`generators/to_scene.py`](../../../generators/to_scene.py) makes it; every output is written from it: the `.eqg` by [`exporters/eq`](../../../exporters/eq) (byte for byte what the builder wrote before), a glTF 2.0 scene for engines by [`exporters/gltf`](../../../exporters/gltf) (`main.py generate --gltf`; Y up, metres, a `collision-colonly` mesh Godot makes solid), and the browser preview and the sidecar beside it. The walk gate and the map files read the scene through [`analyzer/shipped.py`](../../../analyzer/shipped.py), narrowed to the 32 bits a file holds; a shell kept for a partial rebuild stands in only for a mesh with the same `mesh_print`. [`godot/`](../../../godot/README.md) walks an export in Godot 4.8.

A corridor with a set number of steps, a ladder through a hatch and a fifth of `layout.py` are in no case: their own tests guard them.

## Reproducibility

Seeds are 31-bit; stable sub-seeds use `zlib.crc32` of their parts, never Python's salted
`hash()`, which changes from run to run. A build records the seeds it used in the sidecar and `<name>.request.json`. Pinned
seeds are never swapped. A test ([`tests/test_build_order.py`](../../../tests/test_build_order.py)) checks a zone builds the same alone
or after others in one process.

## Safety

- The server binds `127.0.0.1:8000` with an explicit CORS list (the page's two origins) and
  `reload=False`.
- Every write goes through `core/paths.OutputRoot`, which resolves and confines paths to the
  output root (stripping a `\\?\` long-path prefix that Windows can leave under a race) and removes trees without following
  junctions. The EQ install is refused as an output.
- File routes validate each path segment with `fullmatch`.

## Agents and trackers

- One worktree per agent (`scripts/new-worktree.ps1 -Branch agent/<scope>`), torn down from the
  main checkout with [`scripts/remove-worktree.ps1`](../../../scripts/remove-worktree.ps1) (a bare `git worktree remove` follows the
  `node_modules` junction into the main repo).
- Card-format specs: `tasks.md` is an index (checkbox, Card, Type, Size, Depends, Owns); the card
  says what to do and holds a one-line Result. Evidence goes in commits with a
  `Task: <spec>/<n>` trailer; `python scripts/task_status.py` lists ready tasks and which can run
  side by side.
- The integration state ([`ROADMAP.md`](../../../ROADMAP.md), [`README.md`](../../../README.md), [`OPEN.md`](../../../OPEN.md), and the pillar `PLAN.md`,
  `DESIGN.md` and `OPEN.md` files) is written only in the integration step from the main
  checkout (single-writer, unconditional). A slice closes only when its pillar's `DESIGN.md`
  describes what it added and its follow-ups are in `OPEN.md` ([`AGENTS.md`](../../../AGENTS.md), "Closing a slice").
- [`scripts/task_status.py`](../../../scripts/task_status.py) finds slices under `docs/pillars/*/slices/` by folder, short or old spec
  name; it lists ready agent tasks and, apart, ready human tasks as "waiting on the user".
  `--check` flags a slice its pillar's `PLAN.md` or [`ROADMAP.md`](../../../ROADMAP.md) doesn't link, an archive whose
  follow-ups no `OPEN.md` links, and an open-item ID no `OPEN.md` has. `--note` finds trailers
  under any of the slice's names.
- [`scripts/heavy.py`](../../../scripts/heavy.py) `run -- <command>` serialises heavy runs: an OS file lock on `heavy.lock` in the
  main checkout's `.git` (shared by every worktree, released if the process dies), the holder
  in `heavy.holder.json`, every start, wait and end in `heavy.log`.
- [`scripts/check_links.py`](../../../scripts/check_links.py) checks every relative Markdown link and anchor (`--mentions`
  also checks plain doc paths in docs and code comments).

## Performance (what costs what)

- A PFS archive's entries are read where they sit, without copying the archive's tail
  ([step 64](slices/S-64-test-hygiene/tasks.md)); the zone list reads each name block in place too
  ([step 68](slices/S-68-speed-flakes/tasks.md)).
- Every reader of a parsed TER reads `TerFile.column`. With decor off, writing the map files is about a tenth
  of a dungeon's generate and under a quarter of a wilderness's; the map writer reuses the bowl report's walk
  surface ([step 56](slices/S-56-generate-speed/tasks.md)).
- A decor build's cut check judges the floor and Props as the gate reads them, and the gate reuses that
  floor and Prop verdict when the bytes and Placed list match, so a room-graph decor build works out
  its walkable floor once ([step 49](slices/S-49-decor-cost/tasks.md)); an outdoor dungeon's Placed
  list also holds vegetation and Sites; `check_room_props` keeps its verdict per walk surface and reads only
  the Props in the room graph, so that gate reuses it too ([step 56](slices/S-56-generate-speed/tasks.md)).
- Dense trees add about 1.25 s to a huge wilderness with Sites, alone; the tree timing tests compare the median of five
  alternating none/dense CPU-time pairs, so machine load lands on both halves ([step 96](slices/S-96-cheaper-trees/tasks.md)). Footprint
  clips skip pairs provably apart and the GLB's extra meshes skip trimesh's hashing; a rough room draws in about 45 ms
  ([step 113](slices/S-113-draw-speed/tasks.md)). Coverage's pair building and inside-solids test are vectorised, and the rough
  gate's seam test takes about half its old time ([step 122](slices/S-122-build-speed/tasks.md)). Corridor continuity reads its floors
  in batches, the rough gate about 14 s over five 30-room seeds ([step 127](slices/S-127-gate-speed/tasks.md)); local adjacency
  reuses the walk surface's seam answers, about 9.5 s ([step 132](slices/S-132-adjacency-speed/tasks.md)); the outline checks
  read face boxes once and test containment in batches ([step 138](slices/S-138-outline-speed/tasks.md)). Tree coverage keeps
  pixel lists and fills a raster only when read ([step 176](slices/S-176-tree-cost/tasks.md)), and drops canopy pairs before listing
  their pixels ([step 188](slices/S-188-tree-cost-2/tasks.md)); the footprint check labels the free ground once
  ([step 211](slices/S-211-tree-tests/tasks.md)), by its rows' walkable runs ([step 222](slices/S-222-dense-trees/tasks.md)), each model's opening measured once ([step 235](slices/S-235-tree-coverage/tasks.md)).
- A parsed TER keeps its vertex and polygon blocks as numpy record arrays; its `vertices` and
  `polygons` build Python objects only when read, and array readers (`TerFile.column`, the walk
  gate's `build_walk_surface`) never build them ([step 52](slices/S-52-tidy/tasks.md)).
- A 30-room cave Graph Draw takes about 3.2 s ([step 29](../P-5-look-and-feel/slices/S-29-cave-clumps/tasks.md)). A rough 30-room build took about 32 s
  ([step 8](../P-5-look-and-feel/slices/S-8-room-walls/tasks.md)), before `6e10e38` ([step 28](slices/S-28-test-speed/tasks.md)) moved the gate's hot loops onto arrays.
- Outside the gate a sweep build is dominated by decor placement, map outline and outline
  containment ([step 28](slices/S-28-test-speed/tasks.md)).
- The slowest generates are outdoor-dungeon Draws (a 30-room `ice_keep` took 223 s, [step 19](../P-7-engaging/slices/S-19-quality/tasks.md));
  [step 33](../P-2-traversable/slices/S-33-layout-repair/tasks.md) is measuring where generate time goes.
- A raced plan's time was the goblins' pit ramps: the intruder seat re-plans every dug climb at each seat it counts.
  The pit's draw drops its repeats with the same float expressions ([step 362](slices/S-362-plan-speed/tasks.md),
  raced drawn seeds 2001-2010 27.8 to 14.9 s), and a seat counts a pit by its square alone: `_pit_fit` screens the
  shaft and lap count in numpy and draws exactly only within a band of a test's line (`PIT_SCREEN_*`), the pit drawn
  once whole ([step 376](slices/S-376-seat-count/tasks.md), 14.6 to 11.7 s); every spec stays byte-identical.
  Step 154's shape memo already plans each route once per room state, so what is left of the seat is new states: each
  trial seat moves the intruder's rooms, so its breach routes are new plans. The two true repeats are gone: a stair's
  candidates are memoised on what they read (`_stair_candidates`), and an open well's `well_gaps` are drawn once for
  `well_drop` and `_part_open` ([step 379](slices/S-379-route-reuse/tasks.md)).

## Docs

| Doc | Holds |
|---|---|
| [`docs/ARCHITECTURE.md`](../../ARCHITECTURE.md) | the pipeline, the IR, the module map, the north-star rules, the glossary |
| [`docs/STYLE.md`](../../STYLE.md) | house rules for docs: IDs, references and links, plain language |
| `docs/pillars/<pillar>/` | `PLAN.md`, `DESIGN.md` (living), `DECISIONS.md`, `OPEN.md` |
| [`OPEN.md`](../../../OPEN.md) | every open item, one roll-up |
| [`ROADMAP.md`](../../../ROADMAP.md) | one page: in flight, next, every slice with its status, the Done table |
| [`docs/acceptance/`](../../acceptance/README.md) | the manual 3D checklists: the shared one and one file per slice |
| [`AGENTS.md`](../../../AGENTS.md), [`docs/LESSONS.md`](../../LESSONS.md) | always-on rules and lessons for agents, whatever the tool; [`CLAUDE.md`](../../../CLAUDE.md) imports both |
| `docs/pillars/<pillar>/slices/` | one folder per slice (a step's spec) |
| [`docs/umbrella/`](../../umbrella/requirements.md) | the umbrella spec: product requirements and the original design |
| [`history/`](history/README.md) | the legacy task board, the dormant Kiro agent prompts, the old roadmap |
