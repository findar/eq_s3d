# 1 — Templates for today's shapes

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-398-Req-1](../requirements.md#s-398-req-1), [S-398-Req-2](../requirements.md#s-398-req-2). Write the template format (parts, their min widths in H, an optional mirror and turn) and the five templates; make `_score` the template's distance field and the facet cut its polygon; `SHAPES` comes from the rules. A test adds a sixth template from data alone (a T, in a temporary rules file) and draws it through `WallStyle.draw`, so stage D needs no code. Keep it a plain numpy field: no per-Cell Python loop.

## Done when
- [ ] `python scripts/record_rooms.py --check` and the goldens: unchanged, or each move named with why; step 396's sweep (`F:\Dev Projects\eq_s3d-scratch\s396\`) re-run, breaches by rule before and after in the commit; the sixth-template test passes; `tests/test_outline_contract.py` keeps its xfails strict.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- `generators/outline.py`'s docstring (Box, Core, Throat, Cell); step 396's [archive](../../S-396-shape-contract/archive.md); [low poly](../../../../../LESSONS.md): a template doesn't add vertices the Cells wouldn't.

## Result
✔ 9906daf2 · quick ✔ 5249 passed; rooms, worlds, 3000-draw identity and step 396's sweep unchanged; gate and full: lead batch; batch e00bbb39 gate ✔ 855 passed, full 7485 passed, 1 failed (w11 rough wall edge, fixed forward in d230cfca; re-run in the 400-401 batch); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
