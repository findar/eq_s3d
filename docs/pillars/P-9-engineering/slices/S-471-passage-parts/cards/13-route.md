# 13 — The funnel to `passage/route.py`

Index entry: [`tasks.md`](../tasks.md) task 13.

## Goal
The funnel leaves `MeshBuilder`: `add_corridor`, `_emit_route` and `_add_leg` move to `generators/mesh/passage/route.py` as functions taking the builder first, and the class keeps the three names as aliases. `MeshBuilder` then defines only its store's eight methods ([the funnel after the step](../design.md#the-funnel-after-the-step); [S-471-Req-1](../requirements.md#s-471-req-1) to [S-471-Req-3](../requirements.md#s-471-req-3), [S-471-Req-6](../requirements.md#s-471-req-6)). Runs on the step branch after wave 4 is merged.

## Done when
- [x] One `Move:` commit: the three functions in `route.py` as they were, `self.` as `mb.`, docstrings with them; `route.py` imports at its top `NO_PASSAGE` and `PassageContext` from `..context` and `junction`, `mouth`, `opening`, `seam`, `stair` from `.`, and calls the made functions as `seam.split_at_seam(mb, ...)` and so on; it reads the planners (`corridor_route`, `_room_rects`, `bridge_layout`, `winding_legs`, `tunnel_for`, `built_line`, `angled`) from `generators.geometry` inside `add_corridor`'s body, and `ladders.build_leg` inside `_emit_route`'s, as today. `add_corridor = _part_route.add_corridor`, `_emit_route = _part_route._emit_route` and `_add_leg = _part_route._add_leg` on `MeshBuilder`; the three `def`s deleted from `geometry.py`.
- [x] `geometry.py` keeps every top-level import; one only the funnel used gets `# noqa: F401` (the `NO_PASSAGE, BuildContext, PassageContext` line, and any ruff names).
- [x] `python scripts/check_passage.py route` exits 0 (the funnel rule holds); `python scripts/check_passage.py` exits 1 naming only `mesh/corridors.py` and `mesh/openings.py` (task 14's); `python scripts/check_mesh.py` exits 0 with "8 of 8 staying"; `python scripts/check_context.py` exits 0, finding the funnel in `route.py`.
- [x] `python -m pytest tests/test_covered_floors.py tests/test_resize.py tests/test_floor_cuts.py tests/test_gate_outlines.py tests/test_outdoor_dungeon_throat.py -q -n 0` passes (two of them patch `MeshBuilder.add_corridor`).
- [x] `python scripts/equiv.py check --fast` passes before the commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"`, `python -c "import generators.outdoor_dungeon"` and `python scripts/measure_corridors.py --help` succeed in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/route.py` and `geometry.py`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Material order and the passes** (cases 1 and 4 of [what can change the bytes](../design.md#what-can-change-the-bytes)): `add_corridor` moves line for line. The `PassageContext`'s fields and the `_emit_route(...)` call's keyword arguments keep their order; `start` is taken where it is.
- `build_mesh`, the outdoor dungeon, `scripts/measure_corridors.py` and about a dozen tests call `mb.add_corridor`; two tests replace `MeshBuilder.add_corridor` with a spy. The alias is what each reaches: never call `route.add_corridor` directly from `build_mesh`.
- `_add_leg` calls itself (through `split_at_junction` and the Seam) as `mb._add_leg`, the alias: keep it, so a patched method would be reached.
- `look` is a closure of `_emit_route` and moves inside it. The ladder's `from ...ladders import build_leg` stays in the body, where it is today (no import of `ladders` at load).
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ df030281 · 5846 passed; gate and full: lead batch
