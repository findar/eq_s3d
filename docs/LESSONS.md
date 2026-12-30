# Lessons learned: technical gotchas

Hard-won facts discovered during development. Each one cost real debugging time; read before
touching the relevant area so it isn't rediscovered. Always-on, with the rules in
[`AGENTS.md`](../AGENTS.md). Until project-docs task 4 this file was the Kiro
steering file `lessons-learned.md`; the notes from the removed cave pipeline moved to the
design they guide, [P-5 DESIGN "Notes from the removed cave pipeline"](pillars/P-5-look-and-feel/DESIGN.md#notes-from-the-removed-cave-pipeline).

## File formats

- **PFS CRC is NOT reflected zlib CRC32.** It's EQ's own big-endian CRC: polynomial
  `0x04C11DB7`, init 0, case-sensitive, computed over the filename *including* the null
  terminator. Reference: `EQEmu/zone-utilities src/common/pfs_crc.cpp`. Using a standard zlib
  CRC silently breaks name lookup.
- **PFS name blocks can be multi-chunk deflate.** RoF2 name blocks are 35 KB+ and span multiple
  deflate streams; the reader must concatenate chunks.
- **WLD specifics:** magic `0x54503D02`; old-format flag `0x00015500` (16-bit UV); fragment
  `0x36` = mesh; string-hash XOR key is `[0x95,0x3A,0xC5,0x2A,0x95,0x7A,0x95,0x6A]`.
- **EQG collision is per-triangle**, from the polygon's `0x01` flag (confirmed in
  `azone/map.cpp::CompileEQG`). No BSP tree needed. This is why dense organic meshes work as
  collision exactly like hand-made zones.
- **ZON (EQGZ) rotations are radians, yaw first.** An object's three rotation floats are (yaw,
  pitch, roll) in radians, and a region's rotation is one float in radians (stock values mostly
  −π/2). Stock object tilts reach ~0.46 rad. 53 of the 88 stock zones ship ZON as the `EQTZ`
  text format instead, which `core/zon.py` doesn't read.
- **The client reads a zone's light, it doesn't work it out.** It is one colour for each corner,
  in a `.lit` named as the terrain's `.ter` or as the placed object. A terrain with none gets
  (31, 31, 31) and no sun or ambient: a dungeon is an even, nearly black grey ([step 504's design](pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md#how-the-client-lights-a-zone)).
- **The third letter of a lamp's name says what it lights.** `LIB_` is a live lamp and lights
  the walls; any other, such as `LIT_`, lights only what moves ([step 504's design](pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md#how-the-client-lights-a-zone)).
- **A lamp's place is a quarter turn from the mesh.** The client puts a lamp stored at (a, b)
  at (b, -a) of the terrain's vertices; objects and regions need no turn ([step 504's design](pillars/P-5-look-and-feel/slices/S-504-dungeon-light/design.md#how-the-client-lights-a-zone)).
- **Write ZON as version 1; the RoF2 client hides a version 2 file's objects.** Version 2 adds a
  count and an array after every object record. A file with that count at 0 still loads (the
  terrain draws, the log says "Loaded arena.EQG."), but not one tree, Site or Prop shows, and
  it crashed the client once. Every stock RoF2 zone checked (bazaar, anguish) is version 1.
  Found on a local EQEmu server on 2026-11-28 ([`docs/GUIDE.md`](GUIDE.md)); the format gate
  and our own reader passed the bad files. 30 of 35 stock zones also place their terrain as
  object 0, which we don't, and the client doesn't need it.
- **The server's x is the mesh's y, and its y the mesh's x.** Stock EQG zones' server maps
  (`maps/base/<z>.map`, by azone) span their `ter_*.ter` terrain's Y range on X: freeportarena
  map x -526..637, y -261..556 against the terrain's x -261..556, y -526..637; brellsarena and
  arena2 the same (step 420). So every safe point, door and `#goto` is (mesh y, mesh x), and a
  door's heading (EQEmu: 0 faces server +y, 128 server +x) is mirrored, `(512 - h) % 512`
  (`sqlexport.to_server`). The client's in-game map files are a third frame, `(-y, -x)` of the
  mesh (`eqmap.world_to_map`, matching stock bazaar and guildhall). The older note "the
  server's x/y are the build's" read `#loc`, which prints y first; the user's lava zone then
  landed outside the map (2026-12-11).
- **A Spawn ON the ground drops the player through it.** `#loc` read (-1390, 210, 59.03) where
  the mesh's ground is 55.3. A player stands about 3.75 above the ground; outdoor safe points
  get the indoor `+5` lift in the SQL.
- **Two `.eqg` writes are never byte-identical.** `core/pfs.py` puts the write time in the
  archive footer, so reproducibility tests compare `bytes[:-4]`; every archive entry is
  identical run to run.
- **Era/format boundary is Gates of Discord (2003):** Classic→PoP = `.s3d`/WLD; GoD onward =
  `.eqg`. Classic–PoP (the default look) therefore needs the WLD reader, not just the EQG path.

## Geometry / fields

- **Automated structural tests can pass while the 3D viewer shows it's broken.** For major
  geometry changes a passing suite is NECESSARY but NOT SUFFICIENT; confirm in 3D per
  [`docs/acceptance/`](acceptance/README.md). (Seen first with the removed cave backend, whose
  connectivity test passed while its caves rendered as disconnected blobs: the full note is in
  [P-5 DESIGN](pillars/P-5-look-and-feel/DESIGN.md#notes-from-the-removed-cave-pipeline).)
- **Same-axis room pairs need a Z-route, not an L.** Most corridors connect two rooms whose
  facing walls are PARALLEL (both E/W, or both N/S): `_wall_point` always cuts both openings on
  the same (dominant-centre-delta) axis, so this is the common case, not the exception. A
  single-corner **L-bend** cannot serve it: one of its two legs ends up running ALONG a wall
  face instead of out through the opening, so it meets that opening at the wrong XY and (with
  elevation) the wrong floor height, leaving a gap. `geometry.add_corridor` now routes by case:
  **straight** (collinear openings), **Z-corridor** (3 segments: perpendicular stub out of A, a
  cross-jog, perpendicular stub into B, for parallel walls), or **L-bend** (2 segments, only for
  a genuine cross-axis pair). All three go through one `_emit_route` helper that confines the
  WHOLE rise to a single leg (flat before it, flat after), so ramp and stair behave identically
  and both openings land flush regardless of which leg carries. Caught at seed 1955208177 in the
  3D viewer; the earlier "L-bend" framing (seeds 481893615, 1516796975) was the same bug seen
  partially. Regressions: `TestCorridorRouting::test_same_axis_pair_routes_as_z_corridor_flush`
  and `::test_pinned_and_random_seeds_corridors_connect_and_walkable`.
- **A ramp must be SUBDIVIDED or the traversability agent can't climb its own slope.**
  `analyzer.traverse` connects two walkable faces only when their centroids are within
  `max_step_up` (~3u) in Z. A ramp built as a SINGLE quad splits into two triangles whose
  centroids sit `dz/3` apart, so any ramp with `dz > ~9u` reads as an unclimbable gap and every
  room beyond it shows up as a 1000u-away island, even though the floor looks continuous.
  `_add_ramp_corridor` now subdivides the slope into segments that each rise `<= MAX_SEG_RISE`
  (2.5u). A flush floor at the opening is NECESSARY but not sufficient: the per-triangle agent
  is the real bar. (This is also why generated elevation uses ramps, not stairs: stairs would
  need sub-player-height steps to clear the same 3u limit.)
- **Bound elevation by the corridor run, and clamp loop edges too.** Room heights are assigned
  by BFS over the room graph; `_assign_elevation` caps each tree step so
  `|dz| <= run * max_grade` (0.5 ≈ 26.6°, under the agent's 40° cap). But a LOOP (non-tree)
  edge joins two rooms placed down separate tree paths, so its own run never constrained their
  gap, leaving the occasional cliff corridor (seed 4). `_relax_elevation` then pulls every room
  into the walkable Z-band of ALL its neighbours (loop edges included) until the graph settles;
  rooms already consistent don't move, so verticality is preserved.

- **A move out of `geometry` stops a test's patch reaching the moved code.** A test that does
  `monkeypatch.setattr(G, "well_pick", ...)` changes `geometry`'s name only; once the reader lives in
  `generators/shapes/` (or `mesh/`), it reads its own module's name and the patch silently does
  nothing, so the test may still pass while testing the default. Phase 5 step 2 met it twice
  (`_shows_top`, `well_pick`/`SAFE_FALL`). Patch the module that reads the name too, and prove it:
  the test fails without the line, or a spy shows the reader sees the patched value.

- **A layout change moves every open look's rooms.** A look names its rooms by id at a seed; a
  later step that re-lays zones (step 439's wing claim re-laid every graph zone) leaves the link
  building a different room there. The 2026-12-17 answers found five looks pointing at rooms that
  no longer had their plinths, pillars or aisles. After a graph or layout change, re-check each
  open look's named rooms at its seed and re-point the look (the first seed from its old one
  that has the case) before the user looks.

## Performance

- **opensimplex was the bottleneck** (~26 s for a big cave). Replaced with a fully vectorised
  numpy value-noise → ~1 s. Never reintroduce a per-voxel (or per-cell) Python loop.
- The removed cave pipeline's localized-SDF and voxel-budget notes are in
  [P-5 DESIGN](pillars/P-5-look-and-feel/DESIGN.md#notes-from-the-removed-cave-pipeline).

## Web viewer

- **Z-up camera.** The tilt bug was Three.js defaulting to Y-up; the camera is set to Z-up to
  match EQ. Movement/forward vectors assume this.
- **The GLB preview is textured since step 3** (named materials, placeholder or recipe textures
  in the GLB, EQ's UV convention). Before step 3 it used per-material base colours only.
- **Movement keys must be suppressed while typing** in a form field, or WASD flies the camera
  instead of editing the field.

## Environment / tooling (Windows + PowerShell)

- **Shell is pwsh.** Use `;` not `&&`; `$env:VAR` not `%VAR%`; `Remove-Item`, `Get-ChildItem`,
  etc. Never use cmd syntax.
- **Commit messages: heredocs fail in PowerShell.** Hence the message-file rule and the hook's
  blocked words in [`AGENTS.md`](../AGENTS.md), "Commits and branches".
- **`git diff > file.patch` corrupts non-ASCII bytes in PowerShell.** The `>` redirect decodes
  git's raw UTF-8 stdout through the console code page and re-encodes it, mangling em dashes,
  arrows, etc. (`—` → `ΓÇö`). A patch written this way then fails `git apply` with a bytewise
  "patch does not apply" even though the text looks right. Use `git diff --output=file.patch`
  (git writes the file itself, raw bytes), or `git diff | Out-File -Encoding utf8`. Same trap
  for any `git show`/`git cat-file` piped through PowerShell: to inspect raw bytes, go through
  Python `subprocess.run(..., capture_output=True).stdout`, not a PS pipe.
- **A build's bytes depend on the processor and the system, so record hashes on one kind of
  machine.** Ours are recorded on Windows, on an AVX2 processor, with `requirements.txt`'s
  versions. On an AVX-512 processor OpenBLAS takes other routines and the last digit of some
  sums moves: seven quick tests fail there, and pins recorded there never match here (step 453's
  frames were re-pinned that way three times). `OPENBLAS_CORETYPE=Haswell`, set before Python
  starts, gives our hashes on such a machine under Windows. Linux still differs in nine, in its
  own maths library: don't record there. Found with the push run on 2026-12-21 (step 461 task 5).
  Another Windows version has another C maths library too (`sin`, `cos`, `tan`, `exp`): the
  Server one GitHub runs parts 2 of the 38 fast cases, the same way every run. Most of that is
  the last digit of a float, which a hash of the spec or of a `.ter` shows and no mend removes.
  `python scripts/equiv.py check` is exact on the home machine only; the night run there adds
  `--elsewhere`, under which a differing hash fails nothing. One part is a real tie:
  `_lace` in `generators/shapes/boulder.py` picks among equal lacings of a boulder by the last
  digit of their sums. To try another library here, call `ctypes.CDLL("ucrtbase")._set_FMA3_enable(0)`
  before the imports: 14 of the 38 fast cases part (S-492 task 2, 2026-12-29).
- **Never start long-running processes** (servers, watchers) with a blocking shell call; they
  hang. The user runs those manually.
- **`git worktree remove` follows a junction and deletes the TARGET.** The parallel-agent
  worktrees (`scripts/new-worktree.ps1`) share `web/node_modules` via a Windows junction.
  Running a bare `git worktree remove` on such a worktree recurses THROUGH the junction and
  deletes files inside the MAIN repo's `node_modules` (confirmed in a smoke test: it got
  partway, dropping 3 top-level packages, before stalling on a locked `esbuild.exe` and
  prompting for input; a `cd web; npm install` restored it). Always tear down with
  `scripts/remove-worktree.ps1`, which unlinks the junction as a LINK (`cmd rmdir`, no
  recursion) before removing the worktree. Same trap for any manual cleanup: delete a junction
  with `rmdir`/`(Get-Item).Delete()`, never `Remove-Item -Recurse`, which can follow it into the
  target.
- EQ install for analysis lives at `F:\everquest_rof2` (1057 eqg, 1010 s3d).
- **A local EQEmu server for in-client tests** lives in `F:\emu\server`, with a separate test
  client in `F:\emu\rof2_client` ([`docs/GUIDE.md`](GUIDE.md)). Never copy exports into
  `F:\everquest_rof2`. A server started by an agent's shell dies when the command returns, so
  the user starts it (Spire or `server_start.bat`). After installing it, sign out and back in:
  a Spire started before Perl reached the PATH starts zone servers that die at once
  (`0xC0000135`, `perl524.dll`), and it looks like the server restarting.
- **Use `fullmatch`, not `match` with `^…$`, to validate input.** `$` also matches just before a
  trailing `\n`, so `re.match(r"^[A-Za-z0-9_.-]+$", "gen_t\n")` succeeds. The build-file route
  let such a segment reach the filesystem (404 instead of 400); Hypothesis drew one only
  rarely, so step 1b's Property 18 failed about once per thorough run. Fixed in
  `server/app.py` `_safe_segment` and pinned as `@example`s.
- **`Path.resolve` on Windows can keep the `\\?\` prefix under a race.** Python 3.13's
  `ntpath.realpath` resolves through the OS and strips the long-path prefix only if a second
  lookup returns the same path or fails with the same Windows error. If another process is
  creating the path in between (one error "path not found", the next "file not found"), the
  prefix stays, and `\\?\F:\…\output\web` compares UNEQUAL to `F:\…\output\web`. This was the
  parallel test runner's mystery failure on a fresh worktree's first run: four workers import
  `server.app` at once, one hits the race in its import-time `OutputRoot(OUTPUT_DIR).mkdir()`
  and raises `OutsideOutputError: path X resolves outside output root X` (two
  identical-looking paths), so that worker collects fewer tests and xdist reports "Different
  tests were collected between gw0 and gw2". It only happens before `output/web` exists, which
  is why re-runs never failed. Fixed in `core/paths._resolve`, which now strips a leftover
  `\\?\` (and turns `\\?\UNC\` back into `\\`); `tests/test_paths.py` simulates it. Any other
  code comparing resolved paths on Windows should go through `_resolve` or strip the prefix the
  same way. A parallel run that hangs with its workers gone (seen once) is still unexplained:
  kill leftover `python … pytest` processes (`Get-CimInstance Win32_Process` filtered on the
  command line) and run it again.
- **Worktree agents leak edits into the MAIN checkout.** Twice in step 11 (tasks 19 and 10) an
  agent working in `..\eq_s3d-worktrees\<scope>` also left an uncommitted edit to a file in
  `F:\Dev Projects\eq_s3d` (an early draft of its own change), which then blocked the merge.
  Before merging a branch, run `git status` in the main checkout; if a modified file also
  changed on the branch, compare it with the branch's version
  (`git show <branch>:<file> | diff - <file>`) and discard the stray copy only when the branch
  has it. Brief agents to use absolute worktree paths for every edit. One cause, seen in task
  21: a .NET call such as `[System.IO.File]::WriteAllText("rel\path", ...)` resolves a relative
  path against the PROCESS's directory (the main checkout), not PowerShell's `$PWD`, so the
  edit lands in main. Pass .NET file APIs absolute paths.
- **Orphaned pool workers fill the commit limit; a full run then dies.** A sweep's
  `multiprocessing` workers outlive a parent that was killed (a session restart, a stopped
  shell): 18 such `spawn_main` children from four days before held 14.3 GB of committed memory,
  idle. Windows fails an allocation when the commit limit (RAM + pagefile, 49 GB here) is
  spent, whatever the free RAM: full runs then failed with `MemoryError` in a worker, hung with
  no workers left, or died with `0xC00000FD` (a thread that can't commit more stack). Free RAM
  read 19 GB throughout. Before a full or gate run that fails this way, check
  `Win32_OperatingSystem.FreeVirtualMemory` and kill `python.exe` processes whose parent is
  gone (`Get-CimInstance Win32_Process`, parent not running); leave the user's servers.
- **Parallel agents must not share a commit-message file, nor run full suites at once.**
  Worktrees share one `.git` and the session's scratchpad, so two agents writing
  `.git/COMMIT_EDITMSG_TMP` (or one scratch file) overwrite each other: in step 12 a task-6
  commit went in under task 12's message. Give each agent its own file in its own worktree
  (`.commitmsg-<n>.txt`). Three full suites at once ran out of memory (80 MemoryError failures)
  and push time-limit tests over; check for a running `pytest tests/` before starting one, and
  re-run such failures alone.
- **The quick tier is not the full suite.** It skips the `gate` sweeps (every build through the
  gate over seeds/settings) and every `slow` test, which includes goldens and checks on slow
  builds. `slow` means a case took 10 s or more at the `-n` it was timed at, so a test near the
  line can move tiers with the worker count. Tests that only read a module or sweep fixture stay
  unmarked and pay its setup in quick (test_export, test_decor_placement, test_handoffs...).
  Green quick is for iterating; close a task on the full run, plus `-m gate` after geometry,
  layout or gate changes. A branch that changes rooms, passages, shapes or wall pictures on
  purpose also runs the slow files that read them, `-n 0`: `test_properties_build`, `_layout`
  and `_mapgeom`, `test_resize`, `test_texture_conformance`. Nobody had, and five of the six
  failures of the full run of 2026-12-26 were there.
- **A change to any constant of ours can change what a random-draw test draws.** Hypothesis adds to its draws
  the constants of the modules it finds loaded, so a rerun alone once tried other cases, and a real fault
  ([P-5-421](pillars/P-5-look-and-feel/OPEN.md#p-5-421)) was written off as a busy machine for five full
  runs. Since step 492 every run draws from the constants of the whole product: alone or in a full run, a
  test tries the same cases. A new failure after a change may still be an old fault: run its printed
  example on the commit before.
- **`conftest.gated_attempts` must pass the plan's `verticality` to `generate_validated`.**
  Without it the quality Draws judge every plan by `moderate`'s bands, so a `flat` plan failed
  all 32 Draws (~20 s each) and built the lowest score: slow, and not what a user's generate
  builds (main.py and the server both pass it). Found in test-speed task 2 (`d71a268`).

## Design calls already settled (don't relitigate)

- **Tracker writes are single-writer, and that rule is UNCONDITIONAL: do not "optimise" it back
  into a solo-vs-parallel conditional.** Agents update only their own task entries; the
  integration state ([`AGENTS.md`](../AGENTS.md), "Trackers") is written once per landed branch
  at an explicit integration step. The temptation is to say "let the agent update ROADMAP
  directly when it's the only one running." That's the trap: a working agent generally can't
  know whether other agents are live at that moment, so a conditional rule will eventually
  fire in the wrong mode and clobber `ROADMAP.md` at merge. Safety must not depend on knowledge
  the agent doesn't have. One always-on rule costs a little convenience in solo sessions and
  removes an entire conflict class forever.
- TinyKeep layout over BSP/WFC/prefab/pure-random (see the old roadmap's
  ["Deliberately NOT doing"](pillars/P-9-engineering/history/ROADMAP-2026-11-28.md#deliberately-not-doing-and-why)).
- Pacing is analytical (graph-derived), not a full mission-graph grammar.
- Gating adopted only the solvability-invariant idea from graph rewriting.
- Gates/pacing are suggestions: never write them into geometry or collision.
- Doors are runtime records (EQEmu `doors` table), produced by the SQL export, not baked into
  the mesh.
- **A texture blend respects what the two materials are.** Natural ground fades into natural
  ground (grass, dirt, mud, a packed-dirt road). A built surface (tile, flagstone, planks) cuts
  hard where it meets anything else, unless a cause sits on the spot: dirt piled or spilled onto
  it, or a broken floor (construction, a breach, a collapse, a ruin). A tile fading into dirt
  reads wrong unless something put the dirt there. Stock agrees (step 247: built spaces cut hard
  at a doorway).
- Docs live in plain folders, never a tool's folder (project-docs decision 3): specs are slices under `docs/pillars/`, the rules are [`AGENTS.md`](../AGENTS.md).
