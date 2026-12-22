# Archive — S-467 Mesh families

## What landed

## Decisions

- Task 1: `geometry.py` imports each family module on its own line, `from .mesh import <family> as _<family>  # noqa: F401`; the `noqa` stops ruff counting the import as unused until the family's aliases use it. A family task may leave it or drop it; it touches no other task's line.
- Task 1: `python scripts/check_mesh.py <family>` is each family task's "moved" proof (exit 0); with no family it also names any `MeshBuilder` method in no family and not staying, so a new method shows up. The design's table matched the code at `d0b746a7` (122 methods: 99 family, 23 staying).
- Task 2: a moved body that imported from `core` inside it (`_well_walls`' `SHADER_ALPHA` from `core.ter`) takes the same name from a `generators` module that holds it at load (`generators.semantics`), since `check_parts` rejects `generators.mesh.* -> core` and geometry doesn't hold it; continuation lines are re-aligned to their brackets after `self` becomes `mb`.
- Task 3: the bridges family keeps its import line's `noqa` (dropping it would change the line next to pits' and floors', and their merges would touch). The moved continuation lines are re-aligned for the shorter `mb.` (`self.` was two characters longer); the bytes are the same.

## Follow-ups

## Notes
