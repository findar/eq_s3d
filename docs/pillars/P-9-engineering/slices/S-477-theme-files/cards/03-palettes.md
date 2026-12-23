# 3 — The palette tables are built from the theme files

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-477-Req-3](../requirements.md#s-477-req-3) and [S-477-Req-6](../requirements.md#s-477-req-6): in [`generators/semantics.py`](../../../../../../generators/semantics.py) the values of `_THEME_PALETTES` (line 1155), `_TINT_PALETTES` (line 1190), `_DISTRICT_PALETTES` (line 3064) and `PURPOSE_PALETTES` (line 3084) go; the four names stay, built from `ai.themes.themes()` when the module loads ([`design.md`](../design.md#what-reads-the-files)). On its own branch `agent/s477pal`, from the step branch after task 2; runs beside task 4. One `Move:` commit.

## Done when
- [ ] The values are the same. A script in `F:\Dev Projects\eq_s3d-scratch\s477-3\` writes each of the four tables as text, its items in order and again sorted, before the edit and after. The sorted files are equal. The commit body says so, and says where the order differs (it should be `ice_keep` and `lava_forge`, and where the four District themes stand).
- [ ] Order is read by nobody. The commit body lists every reader of the four names (`git grep -n "_THEME_PALETTES\|_TINT_PALETTES\|_DISTRICT_PALETTES\|PURPOSE_PALETTES" -- "*.py"`) with what it does with the order: looks a name up, makes a set, sorts, or iterates. A reader that draws, names or writes by position is a stop: change nothing and report.
- [ ] `git grep -n "\"fortress\": {\|\"war_city\": {" generators/semantics.py` finds no palette row; `python -c "from generators import semantics as s; print(len(s._THEME_PALETTES), len(s._DISTRICT_PALETTES), len(s._TINT_PALETTES), len(s.PURPOSE_PALETTES))"` prints `8 4 3 12`.
- [ ] `python scripts/material_snapshot.py --check` finds no difference.
- [ ] `python -m pytest tests/test_theme_brief.py tests/test_district_purposes.py tests/test_cave_purpose.py tests/test_texture_conformance.py tests/test_wall_textures.py tests/test_material_test_zone.py -q -n 0` passes with no test edited (the tomb brief fixture comes out the same).
- [ ] `python scripts/check_parts.py` passes with no new violation (`generators.semantics` may import `ai.themes`: `generators` may import `model`).
- [ ] `git diff --stat` against the step branch names only `generators/semantics.py`.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Keep the shape readers index: `{theme: {role: ((r, g, b), words)}}`, the colour a tuple of three whole numbers. TOML gives a list; a list is not equal to a tuple, and a colour reaches a material and its texture's name.
- `_TINT_PALETTES[tint]` is today the very same dict as its theme's. Keep it the same object or an equal one; no reader should tell.
- Only the tables change. `_apply_materials` (line 1197) and `_apply_district_materials` (line 3399) are not edited, and nothing else in the file is tidied: phase 4d's later steps and phase 5 step 5 edit it next.
- The module reads the theme files when it loads. A theme a setting's folder adds lands in the tables too; that is meant (wall 4). `ARCHETYPES` (line 235) and the name tests are steps 4 and 5: leave them.
- A test that patches one of the four names patches `semantics`' name, which is still the one read: no test needs a change. If one does, stop and say which ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- If the corpus, the snapshot or the brief differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit ([`design.md`](../design.md#no-build-changes)).
- Task 4 runs beside this one and owns the recipe files: don't touch them.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Delete the scratch folder when done.

## Result
✔ 306c46c2 · quick 6002 passed; gate and full: lead batch
