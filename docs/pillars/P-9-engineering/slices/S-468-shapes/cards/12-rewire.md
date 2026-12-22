# 12 — The gate, routing and the SQL export import from `shapes`

Index entry: [`tasks.md`](../tasks.md) task 12.

## Goal
The modules whose part may not import `generators` read the moved names from `shapes`, so their recorded lines go: the walk gate ([`analyzer/traverse.py`](../../../../../../analyzer/traverse.py)), [`generators/routing.py`](../../../../../../generators/routing.py) and [`generators/sqlexport.py`](../../../../../../generators/sqlexport.py) ([S-468-Req-6](../requirements.md#s-468-req-6), [S-468-Req-2](../requirements.md#s-468-req-2)). After it, the gate imports from `geometry` only `mouth_strips`. Runs in a worktree forked from the step branch after wave 5: `./scripts/new-worktree.ps1 -Branch agent/s468-rewire -BaseBranch agent/s468`.

## Done when
- [x] `traverse.py` imports `_bridge_slots`, `bridge_layout` from `generators.shapes.bridges`; `_door_openings`, `drop_end` from `.doors`; `_solid_ring`, `feature_top_faces` from `.tops`; `is_auto_stair`, `stair_layout` from `.stairs`; `_waypoint_zs` from `.routes`, its one `MeshBuilder._waypoint_zs(...)` call becoming `_waypoint_zs(...)`; and from `generators.geometry` only `mouth_strips`.
- [x] `routing.py`'s two in-body `from .geometry import MeshBuilder` become imports of `_waypoint_zs` and `_leg_ends` from `.shapes.routes`, their calls re-pointed; `sqlexport.py`'s `from .geometry import MeshBuilder, _corridor_openings` becomes imports from `.shapes.routes` and `.shapes.doors`, its calls re-pointed.
- [x] `python scripts/check_parts.py` is clean, its known list without `generators.routing -> generators.geometry` and `generators.sqlexport -> generators.geometry` (`--write`), and nothing added; `analyzer.traverse -> generators.geometry` stays, its comment naming `mouth_strips`.
- [x] `python scripts/check_shapes.py` (no module) exits 0: every name placed, and the gate's only import from `geometry` is `mouth_strips`.
- [x] `python -c "import analyzer.traverse"`, `python -c "import generators.routing"` and `python -c "import generators.sqlexport"` each succeed in a fresh process, and so does `python -c "import generators.routing; import generators.geometry"` (routing first: it must not need geometry loaded).
- [x] `python -m pytest tests/test_sqlexport.py tests/test_winding.py tests/test_corridor_clearance.py tests/test_district_gate.py -q -n 0` passes.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded (its `generate_dungeon` case writes an SQL export). A difference is a bug: stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Re-wire only these three files' imports and the calls through `MeshBuilder` they hold. Every other caller, test and script keeps reading `geometry`, `MeshBuilder` and `builder` until phase 5's last re-export commit ([rule 6](../../../../../REARCHITECTURE.md#rules-for-the-whole-plan)).
- `traverse.py` names `MeshBuilder` in docstrings and comments (`_emit_route`, `add_corridor`, `_leg_ends`): leave the prose.
- `routing.py` says "geometry imports this module" beside its in-body import; with `shapes.routes` there is no cycle, but keep the import in the body (move, don't rewrite).
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 5d51a786 · 5846 passed; gate and full: lead batch (the `analyzer.traverse` part-map comment naming `mouth_strips` not added: outside Owns, see archive)
