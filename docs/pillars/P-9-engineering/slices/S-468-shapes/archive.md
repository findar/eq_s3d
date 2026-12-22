# Archive — S-468 Shapes

## What landed

## Decisions

- Task 1: `geometry.py`'s placeholder lines are `from .shapes import <module> as _<module>  # noqa: F401`, except bridges, pits and stairs, bound as `_bridge_plans`, `_pit_plans` and `_stair_plans`, because `_bridges`, `_pits` and `_stairs` already name the mesh family modules. Each move task replaces only its own line (routes and doors with `_routes` and `_doors`, as their cards say).
- Task 1: `scripts/check_shapes.py` holds 154 names: 146 out of `geometry.py` and `MeshBuilder`, the three measures, `STAIR_SHAPES`, `stair_shape`, `shaft_fits`, and the two new ones. Pits' 46 are geometry's top-level names in lines 1522 to 2241, less `PIT_HOME`, `digging_races`, `_digging_races` and `digs`. The table matched the code at `6912d2c8`. The check compares the old and new objects only for names whose AST read already counts as moved.
- Task 4: each old module imports its measure back where the definition stood (`# noqa: E402`), `shafts` relatively (`from .shapes.measures`), the gate and `embed` absolutely; `embed`'s `__all__` still lists `SLAB`. The old comment now stands in `measures.py`, with a one-line pointer at the old place.

## Follow-ups

## Notes
