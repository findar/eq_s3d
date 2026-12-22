# Archive — S-467 Mesh families

## What landed

## Decisions

- Task 1: `geometry.py` imports each family module on its own line, `from .mesh import <family> as _<family>  # noqa: F401`; the `noqa` stops ruff counting the import as unused until the family's aliases use it. A family task may leave it or drop it; it touches no other task's line.
- Task 1: `python scripts/check_mesh.py <family>` is each family task's "moved" proof (exit 0); with no family it also names any `MeshBuilder` method in no family and not staying, so a new method shows up. The design's table matched the code at `d0b746a7` (122 methods: 99 family, 23 staying).
- Task 4: `_blend_id` imported `core.ter` names in its body; a mesh module can't import `core.ter` without a new part-map line, so `geometry.py` gained `from core import ter as _ter` (two lines at its top, outside the family's own lines) and the moved body reads `_ter.SHADER_BLEND` and the rest through it. Naming the four in geometry instead trips F811 against a later in-function import of `SHADER_BLEND`.

## Follow-ups

## Notes
