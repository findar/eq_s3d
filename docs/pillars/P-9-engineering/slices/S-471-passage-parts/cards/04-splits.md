# 4 — The leg splits: a Seam to `passage/seam.py`, a junction to `passage/junction.py`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
The two modifiers that split a leg leave the funnel. A Seam: `_seam` (geo 1176 to 1185) and the two Seam branches of `_emit_route` (1255 to 1269, the path cut at a Seam; 1309 to 1323, the Seam's leg built in two parts) go to `generators/mesh/passage/seam.py`. A junction: `_junctions`, `_junction_cuts` and `add_junction` (corridors 79 to 132) and `_add_leg`'s loop over `passage.cuts` (geo 1348 to 1362) go to `generators/mesh/passage/junction.py` ([the layout](../design.md#the-layout), [the new functions](../design.md#the-new-functions); [S-471-Req-1](../requirements.md#s-471-req-1) to [S-471-Req-4](../requirements.md#s-471-req-4)). Wave 1, beside tasks 3 and 5: `./scripts/new-worktree.ps1 -Branch agent/s471-splits -BaseBranch agent/s471`.

## Done when
- [x] Commit (a), `Move:`: `_seam` becomes `seam._seam(mb, cor, spec)`; `_junctions`, `_junction_cuts` and `add_junction` move as they are (in-body `from ...routing import ...`); the `_seam`, `_junctions`, `_junction_cuts` and `add_junction` names on `MeshBuilder` are aliases of them; the method and the three functions are deleted from `geometry.py` and `corridors.py`.
- [x] Commit (b), `Move:`: `seam_route` and `split_at_seam` in `seam.py`, `split_at_junction` in `junction.py`, each with the signature [the new functions](../design.md#the-new-functions) gives and the lines it replaces moved into it as they were (`self.` as `mb.`); `_emit_route` and `_add_leg` call them through `_part_seam` and `_part_junction` with `passage=passage`, where the inline code stood, and continue or return on the same results. The two readers normalise (`if passage is None: passage = NO_PASSAGE`, `NO_PASSAGE` imported at each module's top from `..context`); `seam_route` passes it through.
- [x] `python scripts/check_passage.py seam junction` exits 0; `python scripts/check_context.py` exits 0 with the three made; `python scripts/check_mesh.py` exits 0.
- [x] `python -m pytest tests/test_transition_mesh.py tests/test_junctions.py tests/test_wind_route_mesh.py tests/test_gate_transitions.py -q -n 0` passes.
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting it once doesn't find it, stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/seam.py`, `passage/junction.py`, `mesh/corridors.py` and `geometry.py`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Material order** ([what can change the bytes](../design.md#what-can-change-the-bytes), case 1): `_seam` registers the Seam's three materials as `seam=self._seam(cor, spec)` in the `_emit_route(...)` call; that call doesn't change.
- **Fall-throughs** (case 2): `seam_route` returns True after its two winding parts whatever they return (today's `return`), and otherwise `angled and mb._add_winding_leg(...)`; False builds the legs. `split_at_junction` returns True only after its two `_add_leg`s. Keep each `continue` and `return` where it is.
- The first part of a Seam's leg takes the route's own look (`rough, floor_mat, wall_mat, ceiling_mat`), the second the Seam's (`past_rough, *past`), not `look(k)`: move it as it is. `split_at_seam` takes `zs[k]`, `zs[k + 1]` and `axes[k]` from the funnel (case 10), and the over-long slope-share line (geo 1316) moves as it stands.
- `split_at_junction`'s `at` closure stays inside its loop, and both recursive calls go through `mb._add_leg`. `_add_leg` keeps its own `if passage is None` line.
- `split_path`, `path_zs`, `strip_corners`, `slope_share` and `slope_z` are read from `generators.geometry` inside the bodies; `geometry.py` keeps their imports (with `noqa: F401` if ruff asks).
- Tasks 3 and 5 edit other lines of `corridors.py` and `geometry.py` (task 5: `add_corridor`'s loops and `_leg_mouthed`, just below `_add_leg`); stay inside the lines named here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 5ef52a6e, 4c190050 · quick ✔ 5846 passed; gate and full: lead batch
