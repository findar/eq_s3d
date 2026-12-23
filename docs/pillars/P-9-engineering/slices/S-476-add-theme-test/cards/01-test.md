# 1 — The test and its made-up theme file

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-476-Req-1](../requirements.md#s-476-req-1), [S-476-Req-2](../requirements.md#s-476-req-2) and [S-476-Req-4](../requirements.md#s-476-req-4): `tests/test_add_theme.py` and `tests/fixtures/themes/made_up.toml`, as [`design.md`](../design.md#what-the-test-checks) and ["The made-up theme file"](../design.md#the-made-up-theme-file) say. Runs on the step branch `agent/s476`, which the lead makes from master. One `Move:` commit.

## Done when
- [x] `python -m pytest tests/test_add_theme.py -q -n 0 -rx` reports 1 xfailed, and the reason shown names phase 4d step 6.
- [x] `python -m pytest tests/test_add_theme.py -q -n 0 --runxfail` fails, and its output shows the driver's line `check 1:` (the name is not offered). The commit body quotes that line.
- [x] The mark is strict: with `VALID_DUNGEON_THEMES` untouched, a scratch copy of the test whose driver is `raise SystemExit(0)` fails as XPASS(strict). The commit body says so; the copy is not committed.
- [x] `python -c "import tomllib; print(sorted(tomllib.load(open('tests/fixtures/themes/made_up.toml','rb'))))"` prints the design's fields (`colours`, `liquids`, `place`, `surfaces`).
- [x] `git diff --stat master..HEAD` names only the two new files and this slice's docs.
- [x] `Move:` commit; `python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [x] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The driver is a string run with `-c` in a new process, started from the repository root, so it imports this checkout. In a worktree that root is the worktree's: take it from the test file's own path, not a fixed one ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Worktree agents leak edits into the MAIN checkout").
- The driver's build writes under `tmp_path` only.
- Don't patch, append to or import-and-edit anything to make a check reach further: the test is the contract, and task 2 does the probing.
- The colours must be ones no shipped palette uses, or check 3 could find another theme's material. Read `_THEME_PALETTES` and `_DISTRICT_PALETTES` in [`generators/semantics.py`](../../../../../../generators/semantics.py); don't edit the file (phase 4d holds it).
- A `liquids.water` key must be one the build can draw: take it from the values of `WATER_BY_THEME` in [`generators/liquid_looks.py`](../../../../../../generators/liquid_looks.py).
- Mark it `slow` and `xfail(strict=True)`; no `gate` mark. No new marker in [`pytest.ini`](../../../../../../pytest.ini).
- The fixture is a theme file, not a texture slot: add nothing to [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- If a check can't be written as the design says because the code differs (a field name, a result's attribute), follow the code and put the difference in [`archive.md`](../archive.md) "Decisions".
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree.

## Result

✔ `83e0a9bc` · 1 xfailed, `check 1:` shown under `--runxfail`, strict proved, `check_commits` 0 bad. The fast corpus was run by the lead after the commit, not before it (the lead's batch held the heavy-run lock): 38 of 38 the same at `1ec8d4b7`. quick ✔ 5898 passed, 2 failed on a Hypothesis deadline under load (`tests/test_quality.py`), both passing alone; gate and full: lead batch.
