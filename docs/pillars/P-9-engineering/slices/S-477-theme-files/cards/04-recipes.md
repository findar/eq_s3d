# 4 — The theme recipe rows are read from the theme files

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-477-Req-4](../requirements.md#s-477-req-4) and [S-477-Req-6](../requirements.md#s-477-req-6): the 21 rows keyed by a theme's name leave [`styles/texture_recipes.json`](../../../../../../styles/texture_recipes.json); `load_recipes` in [`generators/textures/recipes.py`](../../../../../../generators/textures/recipes.py) (about line 214) takes them from `ai.themes.themes()` ([`design.md`](../design.md#what-reads-the-files)). On its own branch `agent/s477rows`, from the step branch after task 2; runs beside task 3. One `Move:` commit.

## Done when
- [ ] Every name resolves as it did. A script in `F:\Dev Projects\eq_s3d-scratch\s477-4\` writes `resolve(name)` (family, parameters as `json.dumps`, source) for every material name in [`tests/fixtures/material_snapshot.json`](../../../../../../tests/fixtures/material_snapshot.json) and for every `<race>_<key>_<surface>` and `<key>_<surface>` over the 10 races, the 12 themes, the 3 tints and the 3 surfaces, before the edit and after. The two files are equal. The commit body gives the count of names.
- [ ] `python -c "import json; d=json.load(open('styles/texture_recipes.json')); print(len(d['materials']), sorted({m['theme'] for m in d['materials'] if 'theme' in m}))"` prints `60` and `['dungeon', 'ice', 'lava', 'rock', 'water']`.
- [ ] A theme file's bad row is refused in the reader's words: a test in [`tests/test_texture_recipes.py`](../../../../../../tests/test_texture_recipes.py) gives the reader a theme whose row names a family the file doesn't have, and one whose `params` names a parameter the family doesn't take, and gets a `RecipeError` that names the theme.
- [ ] `python -m pytest tests/test_texture_recipes.py tests/test_theme_brief.py tests/test_texture_sheet.py tests/test_theme_texture_survey.py -q -n 0` passes; the tomb brief fixture comes out the same.
- [ ] `python scripts/material_snapshot.py --check` finds no difference.
- [ ] `python scripts/check_parts.py` passes with no new violation.
- [ ] `git diff --stat` against the step branch names only this card's `Owns`.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Add the theme rows to the document before `parse_recipes` (about line 172) checks it, so one check covers both sources. `parse_recipes(doc)` on a document of your own still works with no theme file: the tests at lines 100 to 110 of the test file edit `materials[0]` to `[2]`, the `dungeon` rows, which stay first.
- `load_recipes(path)` with a path reads that file alone, as today.
- `RecipeBook.resolve` picks among `theme` rows by the longest name, so where the theme rows stand in `entries` doesn't change an answer. `_recipe_sets` in [`generators/material_zone.py`](../../../../../../generators/material_zone.py) (line 105) reads `entries` in order into a dict whose users sort or look up; check it still gives the same sets, and don't edit that file.
- [`generators/materials.py`](../../../../../../generators/materials.py) (line 118) reads the JSON itself, but only `set` rows. Leave it.
- The rows keyed by a tint (`water`, `ice`, `lava`) stay in the JSON in this step, though they equal their theme's.
- The JSON's `_comment` says where a theme's rows are now; keep the file's layout otherwise, so the diff shows 21 rows gone and nothing else.
- A parameter's number keeps its kind, and its keys their order: the parameters reach the picture and its cache key. If the script shows a difference, the theme file is wrong (task 2's), not the reader: fix the file on this branch and say so in the commit body.
- The texture sheet rule is not triggered: no new kind of texture part. Don't edit [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- If the corpus, the snapshot or the brief differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit ([`design.md`](../design.md#no-build-changes)).
- Task 3 runs beside this one and owns `generators/semantics.py`: don't touch it.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Delete the scratch folder when done.

## Result
✔ 979996a1 · quick 5998 passed; gate and full: lead batch
