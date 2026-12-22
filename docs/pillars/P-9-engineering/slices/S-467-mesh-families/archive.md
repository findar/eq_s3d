# Archive — S-467 Mesh families

## What landed

| Task | What | Commits |
|---|---|---|
| 1 | `generators/mesh/` with nine family modules, their imports in `geometry.py`, the part-map lines, `scripts/check_mesh.py` | `cbf8dcfa` |
| 2 to 10 | the 99 family methods and 27 private helpers moved, one family per task, each method an alias line on `MeshBuilder`; every build byte for byte | `c9dae0de` to `df9bf018`, `a1cf6d78` (lint baseline) |
| 11 | the fresh check: full corpus 47 of 47, names and bodies audited | `f924afc8` |
| — | the hygiene test resolves relative imports (it read `from .mesh` as the deleted cave module) | `34157be4` |

One merge for the step, `64591110`; `geometry.py` went from 10,362 lines to 5,108.

## Decisions

- Task 1: `geometry.py` imports each family module on its own line, `from .mesh import <family> as _<family>  # noqa: F401`; the `noqa` stops ruff counting the import as unused until the family's aliases use it. A family task may leave it or drop it; it touches no other task's line.
- Task 1: `python scripts/check_mesh.py <family>` is each family task's "moved" proof (exit 0); with no family it also names any `MeshBuilder` method in no family and not staying, so a new method shows up. The design's table matched the code at `d0b746a7` (122 methods: 99 family, 23 staying).
- Task 2: a moved body that imported from `core` inside it (`_well_walls`' `SHADER_ALPHA` from `core.ter`) takes the same name from a `generators` module that holds it at load (`generators.semantics`), since `check_parts` rejects `generators.mesh.* -> core` and geometry doesn't hold it; continuation lines are re-aligned to their brackets after `self` becomes `mb`.
- Task 3: the bridges family keeps its import line's `noqa` (dropping it would change the line next to pits' and floors', and their merges would touch). The moved continuation lines are re-aligned for the shorter `mb.` (`self.` was two characters longer); the bytes are the same.
- Task 4: `_blend_id` imported `core.ter` names in its body; a mesh module can't import `core.ter` without a new part-map line, so `geometry.py` gained `from core import ter as _ter` (two lines at its top, outside the family's own lines) and the moved body reads `_ter.SHADER_BLEND` and the rest through it. Naming the four in geometry instead trips F811 against a later in-function import of `SHADER_BLEND`.
- Task 5: the liquids family keeps its import line's `noqa` (its neighbours' lines belong to floors and features). All six helpers moved: the other `_weld`s and `_floor_z_at` (`outline.py`, `stair_survey.py`, `measure_corridors.py`) are their own functions. The section comment over `_add_lava` stays in `geometry.py` above its alias.
- Task 6: geometry's `from .room_features import PIT, SUNKEN` served only `_add_features`, so it is dropped (ruff F401) and the moved body imports both from `..room_features`; nothing outside read `geometry.PIT` or `geometry.SUNKEN`. The features import line keeps its `noqa`, as bridges' does.
- Task 7: a moved helper that reads a name staying in `geometry` imports it inside its body (`_run_u`'s `_run_sign`, which pits' `_well_face` uses). A known lint finding in a moved body (`_add_planned_stair`'s unused `f`) moves with it; `lint.py` then reports it new until `scripts/lint.py --record` updates `lint_baseline.json`, which no family task owns: the lead records it once after the wave's merges.
- Task 8: a moved signature can't read a geometry name as a default (the module imports nothing of ours at load): `_wall_beside`'s `reach` defaults to `None` and the body sets `BREACH_BESIDE`. When a move takes geometry's last use of a name other modules read through it (`FLAG_PASSABLE`, for `mesh/liquids`), geometry keeps the import with a `noqa: F401`.
- Task 9: geometry's top import from `routing` drops the three names only the corridors family read (`JUNCTION_FLUSH`, `junctions`, `line_run`; nothing else reads them through geometry) and the moved bodies import them from `..routing`, as task 6 did for `PIT` and `SUNKEN`. The family moved in two `Move:` commits (the junctions, end wall, corners and plain legs, then the rough and winding legs with `_two_anchor_runs`), each checked.
- Task 10: the rooms family moved in three `Move:` commits, each fast-checked; all six helpers went with it, and geometry's `import functools` and `import struct`, used only by `_f32` and `_f32_hundredths`, were dropped (as task 6 did) with `mesh/rooms.py` importing both.

## Follow-ups

## Notes

### Task 11: the fresh check (2026-12-22, master `64591110`)

Run by a session that did none of tasks 1 to 10, in its own worktree on `64591110`.

- **Full corpus:** `python scripts/heavy.py run -- python scripts/equiv.py check --jobs 3` (EQ_PATH unset): 47 of 47 cases the same, no re-record. Speed guard: `python scripts/equiv.py check --fast`, run alone, 38 of 38 the same, builds 172 s against 174 s recorded, no warning.
- **Methods:** `python scripts/check_mesh.py` exits 0, "0 family methods still on MeshBuilder; 23 of 23 staying"; `check_mesh.py <family>` exits 0 for each of the nine. `MeshBuilder` holds 99 alias lines (openings 20, floors 17, rooms 14, corridors 13, stairs 10, liquids 9, bridges 7, features 5, pits 4, the design's table) and `_EDGE_SIDE`.
- **Parts:** `python scripts/check_parts.py` exits 0, 69 recorded violations; `scripts/parts.toml`'s diff from `rearch-phase-5-start` adds only the ten `generators.mesh*` module lines, so the known list is the same length.
- **Commits:** `python scripts/check_commits.py rearch-phase-5-start..master`: 37 checked, 0 bad. Every code commit of tasks 1 to 10 (13 of them, `cbf8dcfa` to `2a5f99ee`, plus `a1cf6d78`'s lint baseline) is a `Move:`; the other 10 are each task's docs commit.
- **Merges:** `git log --merges --first-parent rearch-phase-5-start..master` gives `64591110` (the step) and `7eefaaed` (origin/master's content commit `737932b2`, no step work): one merge for tasks 1 to 10.
- **Pages:** the Pages run for `64591110` (Actions run 51028544599) succeeded, its headless-Chromium dungeon step included; Tests and Textures for the same push succeeded too.
- **Lead's batch:** gate 887 passed, 10 xfailed. Full 8255 passed, 2 failed: `test_hygiene.py::test_no_import_of_deleted_field_modules` read geometry's `from .mesh import <family>` lines as the deleted `generators/field/mesh.py`, a false positive fixed on master in `34157be4` (relative imports resolved against the file's package; that version passes here over `64591110`, and the old one fails, as expected); `test_texture_conformance.py::test_y7_recipe_textures_add_at_most_2s` is the known timing test and passed alone here.
- **Patches reach the moved code:** `tests/test_stair_geometry.py`, `test_covered_floors.py`, `test_transition_rules.py` at `-n 0`: 247 passed. `well_pick` and `SAFE_FALL` are read by `stair_layout`, still in geometry; the method patches (`_covers_of`, `_lay_door_sills`, `_add_breach_rim`, `_add_breach_spill`, `add_corridor`) are called through `mb.` in the moved code.
- **Name audit** (old = `64591110^1:generators/geometry.py`, identical to the tag's): of 364 top-level names, 330 still resolve as `geometry.<name>`, 26 are private helpers defined in exactly one `mesh/` module with no use left in geometry, and 7 are the dropped imports the Decisions name (`PIT`, `SUNKEN`, `JUNCTION_FLUSH`, `junctions`, `line_run`, `functools`, `struct`). The 27th helper, `_rail_chains` (pits), is named only in two of geometry's comments. All 123 old `MeshBuilder` members still resolve on the class. No name is defined twice in geometry, the class or any mesh module. Every statement left in geometry (291, imports and the class aside) and the 23 staying methods are AST-identical to before, so the corridors merge's hand-resolved conflict lost and duplicated nothing. No other helper has a user outside its family (`_cross`, `_unit`, `_f32`, `_weld`, `_floor_z_at`, `_clip_half` elsewhere are their own functions).
- **AST comparison:** 126 moved functions (99 methods, 27 helpers), each against its old form with `self` read as `mb`, `staticmethod` dropped, docstrings `cleandoc`ed and in-body imports set aside: 124 identical; the two others are the Decisions' own, `_blend_id` reading `_ter.SHADER_BLEND` and the rest (task 4) and `_wall_beside`'s `reach=None` default set to `BREACH_BESIDE` in the body, with one docstring clause saying so (task 8). The 345 names the moved bodies now import resolve to the same objects old geometry's globals held (`SHADER_ALPHA` from `semantics` equals `core.ter`'s), and no mesh module reads an unbound global (a `symtable` pass).
- **Rule 6:** 135 distinct names that 92 files (63 tests, 5 scripts) import, read or patch on `generators.geometry` or `MeshBuilder`, private ones included (34), all resolve.
- Not run here: `scripts/lint.py` (ruff and mypy aren't installed in the shared env); the gate and full tiers are the lead's.
