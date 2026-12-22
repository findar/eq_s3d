# 5 — The mouth to `passage/mouth.py`

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
A mouth's code outside the legs is one module: `_close_mouth`, `_room_mouths`, `_flared_door`, `_room_flares` and `_corridor_mouths` (openings 355 to 448), `_leg_mouthed` (geo 1374 to 1387), and `add_corridor`'s loop that closes the mouths that didn't splay and its dict of flared doors (geo 1082 to 1090) go to `generators/mesh/passage/mouth.py` ([the layout](../design.md#the-layout), [the new functions](../design.md#the-new-functions); [S-471-Req-1](../requirements.md#s-471-req-1) to [S-471-Req-4](../requirements.md#s-471-req-4)). The splay itself stays inside the rough and winding legs ([where the plan and the code differ](../design.md#where-the-plan-and-the-code-differ)). Wave 1, beside tasks 3 and 4: `./scripts/new-worktree.ps1 -Branch agent/s471-mouth -BaseBranch agent/s471`.

## Done when
- [x] Commit (a), `Move:`: the five functions in `mouth.py` as they were (in-body `from ...geometry import ...`); `_leg_mouthed` as `mouth._leg_mouthed(mb, x0, y0, x1, y1, along_x, passage=None)`; the six names on `MeshBuilder` are aliases; deleted from `openings.py` and `geometry.py`.
- [x] Commit (b), `Move:`: `close_mouths(mb, passage=None)` and `flared_mouths(mb, cor, spec, passage=None)` in `mouth.py`, each normalising `passage`, holding the lines they replace; `add_corridor` calls `_part_mouth.close_mouths(self, passage=passage)` and `flared = _part_mouth.flared_mouths(self, cor, spec, passage=passage)` where the loop and the dict stood, their comments with them.
- [x] `python scripts/check_passage.py mouth` exits 0; `python scripts/check_context.py` exits 0 (`_leg_mouthed` found in `mouth.py`, the two made); `python scripts/check_mesh.py` exits 0.
- [x] `python -m pytest tests/test_rough_corridors.py tests/test_floor_joins.py tests/test_door_width_ceiling.py tests/test_walls_mixed.py -q -n 0` passes.
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting it once doesn't find it, stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only `passage/mouth.py`, `mesh/openings.py` and `geometry.py`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Material order** (case 1 of [what can change the bytes](../design.md#what-can-change-the-bytes)): `_corridor_mouths` registers each room's wall material while `add_corridor` makes the `PassageContext`; that line doesn't move.
- **The closed mouths before the trims** (case 4): `close_mouths` adds faces that `_trim_door_ends` and `_wrap_reveals` then cut. It goes exactly where the loop was, then `flared_mouths`, then `_trim_door_ends`.
- **Order of the mouths** (case 5): iterate `passage.mouths` as it is; no sorting, no copy into a set.
- The rooms read `_room_mouths` and `_room_flares` through the builder (`mesh/rooms.py`): their aliases are how they reach the moved code.
- `_leg_mouthed` keeps its two `mb._door_runout(..., passage=passage)` calls; `_add_leg` keeps calling `self._leg_mouthed(..., passage=passage)`.
- Tasks 3 and 4 edit other lines of `geometry.py` (task 4: `_add_leg`'s loop, just above `_leg_mouthed`); stay inside the lines named here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ a28ed36d · quick ✔ 5846 passed; gate and full: lead batch
