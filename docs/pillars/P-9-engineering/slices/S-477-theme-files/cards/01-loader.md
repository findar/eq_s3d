# 1 — The theme loader

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-477-Req-1](../requirements.md#s-477-req-1) and [S-477-Req-6](../requirements.md#s-477-req-6): `ai/themes.py`, the one loader of theme files, as [`design.md`](../design.md#the-loader) and ["The theme file"](../design.md#the-theme-file) say, with its line in the part map and its tests. Nothing reads it yet, so no build can change. Runs on the step branch `agent/s477`, which the lead makes from master after `agent/s476` is merged. One `Move:` commit.

## Done when
- [ ] `python -c "import ai.themes as t; print(t.THEMES_SETTING, t.load_theme, t.load_themes, t.themes)"` prints `EQ_S3D_THEMES` and three functions.
- [ ] `python -m pytest tests/test_theme_files.py -q -n 0` passes. Its tests: the step 476 fixture (`tests/fixtures/themes/made_up.toml`) loads with its place, colours, words, liquids and three rows; a folder named in the setting is read as well as the shipped one (the test calls `load_themes` with folders of its own, and one test sets the setting with `monkeypatch.setenv` and calls the function that reads it); themes come out by `place` then name; each bad file of the design's list is refused with the file and the field in the message; two files of one name are refused.
- [ ] `python scripts/check_parts.py` passes with `ai.themes` in `[parts.model]` and no new line under `violations`.
- [ ] `git diff --stat master..HEAD` names only this card's `Owns` and this slice's docs.
- [ ] [`archive.md`](../archive.md) "Decisions" says what was settled: the loader's names, that the setting is read from the environment only (not `.env`), what the loader refuses, and what it leaves to the recipe reader.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The module is in the `model` part: it imports the standard library only. Not `core.env`, not `generators`, not `ai.schema` ([`design.md`](../design.md#where-the-plan-and-the-code-differ), points 5 and 7).
- `import ai.themes` runs `ai/__init__.py` first, which loads `ai.expand` and through it `generators.semantics`. That is fine today; task 3 makes `semantics` import this module, so keep it free of any import that leads back.
- `themes()` keeps its answer for the process. A test that wants other folders calls `load_themes`; it does not clear a cache in a module another test reads ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- The shipped folder `rules/themes/` does not exist until task 2: an absent shipped folder gives no themes, with no error.
- Validate a name or a value with `fullmatch`, not `match` with `^…$` ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Use `fullmatch`").
- A row's `params` are kept as TOML gives them: don't turn a whole number into a decimal or sort the keys.
- [`rules/topology/themes.toml`](../../../../../../rules/topology/themes.toml) is another thing; don't read it here.
- No file phase 5 or phase 4d holds is edited. If you need one, stop and say so.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ cc1266eb · quick 5995 passed; gate and full: lead batch
