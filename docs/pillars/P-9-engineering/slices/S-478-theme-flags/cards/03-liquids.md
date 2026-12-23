# 3 — The liquid looks are read from the theme files

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-478-Req-3](../requirements.md#s-478-req-3) and [S-478-Req-5](../requirements.md#s-478-req-5): in [`generators/liquid_looks.py`](../../../../../../generators/liquid_looks.py) the rows of `WATER_BY_THEME` (line 25) and `SLIME_BY_THEME` (line 38) go; the two names stay, built from `ai.themes.themes()` when the module loads ([`design.md`](../design.md#what-reads-the-files)). This takes down wall 5 of the [step 476 archive](../../S-476-add-theme-test/archive.md#decisions). On the step branch, after task 2. One `Move:` commit.

## Done when
- [ ] The lead has settled [step 424](../../../../P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md) task 1's claim on this file ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 10). If the lead's word is not in this slice's [`archive.md`](../archive.md), stop and ask.
- [ ] The values are the same. `tables.py` (task 2's, in `F:\Dev Projects\eq_s3d-scratch\s478\`) is run after the edit: the two tables' sorted items equal `before.txt`'s, and `water_look` and `slime_look` give the same answers over the 4 zone types by the 12 themes and no theme. The commit body says so and says where the order differs.
- [ ] Order is read by nobody in a build. The commit body lists every reader (`git grep -n "WATER_BY_THEME\|SLIME_BY_THEME" -- "*.py"`) with what it does with the order ([`design.md`](../design.md#key-order-readers)).
- [ ] `git grep -nE "\"(temple|tomb|warren|cave|lava_forge)\"" generators/liquid_looks.py` finds nothing; `python -c "from generators import liquid_looks as l; print(len(l.WATER_BY_THEME), len(l.SLIME_BY_THEME))"` prints `9 5`.
- [ ] Import order: `python -c "import generators.liquid_looks"`, `python -c "import generators.layout"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python -m pytest tests/test_liquid_looks.py tests/test_theme_brief.py -q -n 0` passes with no test edited.
- [ ] `python scripts/material_snapshot.py --check` finds no difference.
- [ ] `python scripts/check_parts.py` passes with no new violation.
- [ ] `git diff --stat` for the commit names only `generators/liquid_looks.py` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Only the two tables change. `water_look`, `slime_look`, `apply_liquid_looks` and `fall_material` are not edited: a city's sewer and open country's lake are zone types, not themes, and stay in code.
- `ai.themes` may be imported at the module's top ([step 477 archive](../../S-477-theme-files/archive.md#decisions), decision 12). The module imports `semantics` inside its functions today; leave those where they are.
- [`scripts/texture_gallery.py`](../../../../../../scripts/texture_gallery.py) (line 210) and [`tests/test_liquid_looks.py`](../../../../../../tests/test_liquid_looks.py) import both names: they must stay dicts of theme to look. No test patches them; if one needs a change, stop and say which ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- Another session owns the liquids' pictures ([`generators/textures/painters/liquids.py`](../../../../../../generators/textures/painters/liquids.py), `LIQUID_LOOKS`). Don't touch them. Before the commit, `git fetch origin` and `git log --oneline master..origin/master -- generators/liquid_looks.py generators/textures/`; if anything is there, stop and tell the lead.
- If the corpus or the snapshot differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit ([`design.md`](../design.md#no-build-changes)).
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 2324c470 · quick 6047 passed; gate and full: lead batch
