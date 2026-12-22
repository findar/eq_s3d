# Archive — S-468 Shapes

## What landed

## Decisions

- Task 1: `geometry.py`'s placeholder lines are `from .shapes import <module> as _<module>  # noqa: F401`, except bridges, pits and stairs, bound as `_bridge_plans`, `_pit_plans` and `_stair_plans`, because `_bridges`, `_pits` and `_stairs` already name the mesh family modules. Each move task replaces only its own line (routes and doors with `_routes` and `_doors`, as their cards say).
- Task 1: `scripts/check_shapes.py` holds 154 names: 146 out of `geometry.py` and `MeshBuilder`, the three measures, `STAIR_SHAPES`, `stair_shape`, `shaft_fits`, and the two new ones. Pits' 46 are geometry's top-level names in lines 1522 to 2241, less `PIT_HOME`, `digging_races`, `_digging_races` and `digs`. The table matched the code at `6912d2c8`. The check compares the old and new objects only for names whose AST read already counts as moved.
- Task 2: geometry keeps `SEAM_END` as a re-export (`noqa: F401`) because `transitions` reads it through geometry; `_routes` drops its `noqa`, as the aliases use it. `SEAM_END` stood at line 2524 (not 2508) and has a trailing comment only, which moved with it.
- Task 3: the card matched the code (`WALL_ROW` at line 2833, the four functions at 4401 to 4450). `tops.py` takes `math`, `typing` and `..zone_spec` at its top; geometry keeps every import, since its other code still reads them. `test_geometry_feature_tops.py`'s `G._shows_top` patch now reaches only the mesh `features` module, not `feature_tops`; the test still passes, since the patched build has no top face for `feature_top_faces` to find.
- Task 4: each old module imports its measure back where the definition stood (`# noqa: E402`), `shafts` relatively (`from .shapes.measures`), the gate and `embed` absolutely; `embed`'s `__all__` still lists `SLAB`. The old comment now stands in `measures.py`, with a one-line pointer at the old place.
- Task 6: the card matched the code (`DOOR_TRIM_REACH` and `DOOR_FIT_TOL` at 2815 and 2818, `_door_planes` at 3333). The trim comment stays over `DOOR_TRIM_TOL` in geometry, `DOOR_TRIM_REACH` takes a two-line note in `doors.py`; `_doors` drops its `noqa`, as the alias uses it. No test or script patches a moved name or a name the moved code reads.

## Follow-ups

## Notes
