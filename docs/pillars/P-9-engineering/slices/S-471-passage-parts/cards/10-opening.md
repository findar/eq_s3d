# 10 — The frame or breach to `passage/opening.py`, the hidden wall to `passage/hidden.py`

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
What is left of `mesh/openings.py` goes to two per-end modifiers. A frame or breach: `_trim_breach_head` (openings 316 to 352), `_add_opening`, `_add_breach_rim`, `add_breach_break`, `_wall_beside`, `_break_wall`, `_put_tri`, `_add_broken_piece`, `_add_breach_spill` (538 to 899), their helpers `_ring_triangles`, `_det3`, `_clip_half`, `_tri_normal`, `_RimStrip`, `_unit`, `_cross`, `_dot` (26 to 157), and `add_corridor`'s jamb line (geo 1051 to 1056), to `generators/mesh/passage/opening.py`. A hidden wall: `add_hidden_wall` (160 to 216) to `generators/mesh/passage/hidden.py` ([the layout](../design.md#the-layout), [the new functions](../design.md#the-new-functions); [S-471-Req-1](../requirements.md#s-471-req-1), [S-471-Req-2](../requirements.md#s-471-req-2), [S-471-Req-6](../requirements.md#s-471-req-6)). `openings.py` is left with its docstring and top imports; task 14 deletes it. Wave 3, beside tasks 9 and 11: `./scripts/new-worktree.ps1 -Branch agent/s471-opening -BaseBranch agent/s471` once wave 2 is merged.

## Done when
- [x] Commit (a), `Move:`: the nine functions and eight helpers in `opening.py` as they were, in-body imports one dot deeper, its top imports (`math`, `random`, `typing`); deleted from `openings.py`; their nine aliases (geo 786 aside: 1111, 1187 to 1203 but 1197) point there.
- [x] Commit (b), `Move:`: `add_hidden_wall` in `hidden.py`; deleted from `openings.py`; the alias (geo 786) re-pointed.
- [x] Commit (c), `Move:`: `opening_jambs(cor)` in `opening.py` holding `t = cor.transition` and the jamb line as they stood (the over-long `if` line as it is), reading `OPENING_INTO_WALL` from `generators.geometry` in its body; `add_corridor` sets `opening = _part_opening.opening_jambs(cor)` where the jamb line was, after `start = len(self.polygons)`, the comment above it kept.
- [x] `python scripts/check_passage.py opening hidden`, `python scripts/check_context.py` and `python scripts/check_mesh.py` exit 0; `openings.py` defines nothing.
- [x] `python -m pytest tests/test_transition_rules.py tests/test_hidden_walls.py tests/test_gate_transitions.py tests/test_transition_mesh.py -q -n 0` passes (`test_transition_rules.py` spies on `_add_breach_rim` and `_add_breach_spill` on the class).
- [x] `python scripts/equiv.py check --fast` passes before each commit, with no re-record and no warning that it took over 15% longer than recorded. A difference is a bug in the move: if splitting it once doesn't find it, stop and report to the lead; never re-record.
- [x] `python -c "import generators.geometry"` succeeds in a fresh process; `python scripts/check_commits.py agent/s471..HEAD` finds no bad commit; `git diff agent/s471 --stat` shows only the two new modules, `mesh/openings.py` and `geometry.py`.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- **Random draws** (case 3 of [what can change the bytes](../design.md#what-can-change-the-bytes)): `_add_opening` makes the breach's `Random`, draws from it and hands it to `_add_breach_rim`, which draws more and stores a second one in `mb.ctx.breach_rims` for `add_breach_break`. All three move in commit (a), unchanged.
- **The spies** ([`LESSONS.md`](../../../../../LESSONS.md)): `_add_opening` calls `mb._add_breach_rim` and `_add_breach_rim` calls `mb._add_breach_spill`; keep both through `mb.`, so the class patches reach them.
- `t = cor.transition` serves only the jamb line (`add_corridor` reads `cor.transition` again further down): it goes into `opening_jambs`. `opening_jambs` registers no material and sits where the line was (case 1).
- `_wall_beside`'s `reach` defaults to None and its body sets `BREACH_BESIDE` ([step 467 decision](../../S-467-mesh-families/archive.md#decisions), task 8): move it as it is.
- `_clip_half`, `_unit` and `_cross` are also other modules' own functions (`room_context.py`, `routing.py`, `sites/placement.py`): leave those alone.
- Task 11 deletes `_bridged_wall` just above the `_add_opening` alias, with the blank line above it: change only the alias lines here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ b22add33 · 5846 passed; gate and full: lead batch
