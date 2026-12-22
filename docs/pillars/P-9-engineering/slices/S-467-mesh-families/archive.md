# Archive — S-467 Mesh families

## What landed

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
