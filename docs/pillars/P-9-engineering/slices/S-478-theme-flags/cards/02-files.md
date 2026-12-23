# 2 — The 12 theme files say what each theme has

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-478-Req-2](../requirements.md#s-478-req-2) and [S-478-Req-5](../requirements.md#s-478-req-5): each file in `rules/themes/` gains its theme's liquids, flags, profile, wood, pairs and pool rows, with today's values ([`design.md`](../design.md#what-each-shipped-file-gains)). The script that proves every later task is written here. No reader reads the new fields yet. On the step branch, after task 1. One `Move:` commit.

## Done when
- [ ] `F:\Dev Projects\eq_s3d-scratch\s478\tables.py` writes, as text, each name of [`design.md`](../design.md#no-build-changes)'s table and each reader's answers it lists, in order and again sorted. It is run on this branch before any file is edited: `before.txt`. Neither is committed; both stay in the scratch folder until task 8.
- [ ] The values are the code's. A second script there compares the files with the tables as they stand in code: `WATER_BY_THEME` and `SLIME_BY_THEME` ([`generators/liquid_looks.py`](../../../../../../generators/liquid_looks.py), lines 25 and 38), `ISLAND_THEMES`, `LAVA_DISTRICTS`, `SUMP_SLIME` and the three theme rows of `FLOOR_POOLS` ([`generators/semantics.py`](../../../../../../generators/semantics.py), lines 1631 to 1757), `LAVA_THEMES` ([`generators/wilderness/matrix.py`](../../../../../../generators/wilderness/matrix.py), line 1148), `_NEXT_PAIRS` and `_CONTRAST_PAIRS` ([`generators/districts.py`](../../../../../../generators/districts.py), lines 614 and 629), `_DUG` and `PURPOSE_PROFILE` ([`ai/expand.py`](../../../../../../ai/expand.py), lines 330 and 238), `LADDER_WOOD` ([`generators/ladder.py`](../../../../../../generators/ladder.py), line 94), and `PIT_HOME` ([`generators/geometry.py`](../../../../../../generators/geometry.py), line 251). It prints 9 water looks, 5 slime looks, 1 theme with islands, 1 with lava, 2 with slimy sumps, 3 pool rows, 1 theme not torch-lit, 28 pairs beside and 17 against (56 and 34 names), 3 dug themes, 1 profile, 12 woods (9 planks with a colour, 3 `crude_timber`), 1 home whose races dig, and no difference. The commit body gives its output.
- [ ] A test in `tests/test_theme_files.py` holds the shipped files' pairs to both sides: if a file lists a theme `beside` or `against`, that theme's file lists it back.
- [ ] `python -m pytest tests/test_theme_files.py tests/test_rule_registry.py tests/test_rule_templates.py tests/test_rule_schema.py tests/test_rule_forms.py -q -n 0` passes: every file loads, passes the family's check, and uses only fields the template has.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Write the new lines from the tables with a scratch script, then read each file: it is short enough to check by eye. Keep what step 477 wrote as it is ([step 477 archive](../../S-477-theme-files/archive.md#decisions), decision 6): the new top-level keys go before the first table, the new tables after `[colours.*]`.
- Write only what a theme has. A flag that is false, a liquid that is the default and a `[wood]` a theme lacks are left out. `cave` is the one file that writes `torchlit`.
- A `[[pools]]` row's `chance` is the number in code: `0.3`, `0.2`, `0.15`. A wood's colour is whole numbers.
- `warren`, `mine_delve` and `cave` have a `[wood]` with a `painter` and no `rgb`: a Site painter keeps its own colour.
- The fissure rows of `FLOOR_POOLS` that hold in a lava theme are not `[[pools]]` rows: they stay in code behind the `lava` flag ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 5).
- `"warren"` as a key of `FLOOR_POOLS` and of `ROOM_TYPES` is a room type, not the theme.
- Each pair goes in both files. `_NEXT_PAIRS` has 28 and `_CONTRAST_PAIRS` 17; no pair is in both.
- This task edits no reader: the tables stay in code until tasks 3 to 7, so `before.txt` is the code's own values.
- The test of the pairs is the only new test: the values are held by the script here and by the tests that already pin them ([`tests/test_liquid_looks.py`](../../../../../../tests/test_liquid_looks.py), [`tests/test_district_purposes.py`](../../../../../../tests/test_district_purposes.py), [`tests/test_ladder_model.py`](../../../../../../tests/test_ladder_model.py)).
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Big files go under `F:\Dev Projects\eq_s3d-scratch\`.

## Result
✔ 09fa5e5c · quick 6044 passed; gate and full: lead batch
