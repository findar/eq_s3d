# 14 — The emptied family modules go

Index entry: [`tasks.md`](../tasks.md) task 14.

## Goal
`generators/mesh/corridors.py` and `generators/mesh/openings.py`, which define nothing after tasks 3 to 12, are deleted in a commit of their own ([rule 4](../../../../../REARCHITECTURE.md#rules-for-the-whole-plan); [S-471-Req-7](../requirements.md#s-471-req-7)), with `geometry.py`'s two import lines for them and their two lines in the part map. Runs on the step branch after task 13.

## Done when
- [x] One `Move:` commit: `git rm` of the two modules; `geometry.py` loses `from .mesh import corridors as _corridors` and `from .mesh import openings as _openings`; `scripts/parts.toml` loses `generators.mesh.corridors` and `generators.mesh.openings`. Nothing else.
- [x] `git grep -nE "mesh\.(corridors|openings)|mesh/(corridors|openings)\.py|_corridors\.|_openings\."` finds no code that reads either module; a docstring or comment naming one (in `geometry.py` or the passage modules) names the new module instead. A mention outside this task's `Owns` is listed in the commit message for the close, not edited.
- [x] `python scripts/check_passage.py` exits 0 (the step's own "done"); `python scripts/check_mesh.py`, `python scripts/check_context.py` and `python scripts/check_shapes.py` exit 0; `python scripts/check_parts.py` is clean and its known list is the same as at the step's start.
- [x] `python -c "import generators.geometry"` and `python -c "import generators.outdoor_dungeon"` succeed in a fresh process; `python -m pytest tests/test_hygiene.py -q -n 0` passes.
- [x] `python scripts/equiv.py check --fast` passes before the commit, with no re-record and no warning that it took over 15% longer than recorded; `python scripts/check_commits.py master..HEAD` finds no bad commit over the whole step branch.
- [x] Quick tier ✔; gate and full: lead batch, on this branch's tip, before its merge into master.

## Pitfalls
- Check first that both modules define nothing (`python scripts/check_passage.py` names them as the only problem): a function left in one is a task that didn't finish, a question for the lead.
- The lead runs `scripts/lint.py --record` once after the waves if moved known findings show as new ([step 467 decision](../../S-467-mesh-families/archive.md#decisions), task 7); this task doesn't touch `lint_baseline.json`.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ 664e3be9 · 5846 passed; gate and full: lead batch
