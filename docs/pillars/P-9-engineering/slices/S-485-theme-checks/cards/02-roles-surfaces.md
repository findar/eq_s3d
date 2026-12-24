# 2 — A test holds every theme to every colour role and every surface

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-485-Req-3](../requirements.md#s-485-req-3) and [S-485-Req-5](../requirements.md#s-485-req-5): [`tests/test_theme_files.py`](../../../../../../tests/test_theme_files.py) gains tests that hold every shipped theme to every colour role any shipped theme lists, and every surface of every shipped theme to a recipe, with the ones that take the fallback pinned by name ([`design.md`](../design.md#every-role-and-every-surface)). No theme file and no module is edited. On the step branch `agent/s485`. One `Move:` commit; the bytes hold because the task edits a test file only.

## Done when
- [ ] Roles: a test takes the roles from the shipped files (the union of every file's `colours`), and holds that every shipped theme lists each of them, each with three whole numbers 0 to 255 and words that are not blank. It names no role. Today the union is `floor` and `wall`; the commit body says so.
- [ ] It fails when it should: with a scratch folder that holds copies of the shipped files and one `[colours.ceiling]` table added to one of them, the same check (given that folder) fails naming the 11 themes that lack the role. Say how it was shown in the commit body; nothing under `rules/` is edited.
- [ ] Surfaces: a test holds, for every shipped theme and every surface of `ai.themes.SURFACES`, that `load_recipes().resolve(f"{theme}_{surface}")` is a recipe whose family is one of the book's families. Where the theme's file has a row for the surface, the recipe's `source` is `"theme"` and its family the row's. Where it has none, the recipe's family is the book's fallback for that surface.
- [ ] The pin: the pairs with no row of their own are exactly [`design.md`](../design.md#every-role-and-every-surface)'s 15 (`war_city`, `warren`, `corrupted_sanctum` and `mine_delve` for all three surfaces; `lava_forge`, `ice_keep` and `cave` for the ceiling), written once in the test by name, with a comment that says a row added to a theme file edits the pin in the same commit. `python -c "from ai.themes import themes, SURFACES; print(sum(1 for t in themes() for s in SURFACES if s not in {r.surface for r in t.surfaces}))"` prints `15`.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_theme_files.py -q -n 0 --durations=5` passes; the new tests build no zone, are not marked `slow` or `gate`, and each takes under 10 s (the commit body gives the times). No other test of the file is edited, and `_SHIPPED` is still written once.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" says what the tests hold, that 15 of 36 surfaces take the fallback and which, and that the roles are taken from the files.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Don't make the plan's sentence true by editing data: no row is written into a theme file, and no role is added. The test holds what the files say today ([`requirements.md`](../requirements.md#not-in-this-step)).
- No shared build is used and none is added: these tests read files and resolve names; they build no zone.
- [`tests/test_theme_files.py`](../../../../../../tests/test_theme_files.py) already holds part of this: the test at line 309 holds each theme's roles to `["floor", "wall"]` and its colours to `PURPOSE_PALETTES`, and the test at line 325 holds each file's own rows to what they resolve to and counts the rows by theme. Leave both as they are. The new tests add what they don't hold: that the roles are the same in every file whatever they are, and the surfaces a file has no row for.
- Read the shipped folder (`T.load_themes([T.THEMES_DIR])`, as `_shipped()` does), not `themes()`: the suite drops the setting, but the test is about the shipped files.
- `load_recipes()` keeps its answer for the process and reads `themes()`. The suite's `conftest.py` drops `EQ_S3D_THEMES`, so it holds the shipped themes; don't clear its cache.
- A `theme` row matches a set equal to the theme's name or ending in `_<name>`, so resolve `<theme>_<surface>` and nothing longer.
- Another session owns [`rules/themes/tomb.toml`](../../../../../../rules/themes/tomb.toml) ([step 482](../../../../P-5-look-and-feel/slices/S-482-tomb-roof-slabs/tasks.md)). The tomb has all three rows; pin which rows exist, never a row's family or parameters. Before you start, `git fetch origin` and `git log --oneline master..origin/master -- rules/themes/`: if a row was added or dropped there, tell the lead.
- If the corpus differs, the cause is not this task (it edits a test only): stop and report.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Scratch files go under `F:\Dev Projects\eq_s3d-scratch\s485\`, and are deleted when the task is done.

## Result
✔ 22d2ddab · quick ✔ 6096 passed; gate and full: lead batch
