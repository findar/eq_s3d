# 3 — Tests hold every reader and the page's list to the files

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-484-Req-2](../requirements.md#s-484-req-2) and [S-484-Req-3](../requirements.md#s-484-req-3): `tests/test_theme_list.py` (new) holds the list to the theme files, the web page's list and the Pages bundle to the same files, and, in a fresh process with a setting's folder, every reader of the list to the folder's theme ([`design.md`](../design.md#the-new-tests)). [`tests/conftest.py`](../../../../../../tests/conftest.py) drops `EQ_S3D_THEMES` from the environment at its top, so a run tests the shipped themes whatever the caller's shell holds ([`design.md`](../design.md#tests-that-name-the-list)). On the step branch, after task 1. One `Move:` commit.

## Done when
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_theme_list.py -q -n 0 --durations=0` passes: the four tests of [`design.md`](../design.md#the-new-tests), none marked `slow` or `gate`, none building a zone, each under 10 s (the commit body gives the times).
- [ ] Test 1 fails when it should: with a scratch copy of `ai/schema.py` that writes one theme's name back in quotes, the test fails naming the line. Say how it was shown in the commit body; the scratch copy is not committed.
- [ ] Test 2 holds the order: `/api/controls`'s `dungeon_theme.values` equals `[t.name for t in ai.themes.load_themes([ai.themes.THEMES_DIR])]` as a list, not as a set; every value is a key of `words`; `main`'s `--dungeon-theme` choices are `""` then the same list.
- [ ] Test 3 holds the Pages bundle without building it: every `rules/themes/*.toml` is under a folder `scripts.build_pages.PY_DIRS` names and is kept by its `SKIP_DIRS` and `SKIP_SUFFIXES`.
- [ ] Test 4 runs one child process with `EQ_S3D_THEMES` naming a temporary folder that holds a copy of [`tests/fixtures/themes/made_up.toml`](../../../../../../tests/fixtures/themes/made_up.toml), and holds, in the child: the list ends with the fixture's name; `ruleset._WHEN_TEXT["theme"]`, `rule_registry.core_names()["theme"]`, both pick lists of `rule_schema`, the server's listing (and its `words`) and `main`'s choices each hold it, last; and each of the six rule-file checks takes its shipped file's data with one row added under the fixture's name ([`design.md`](../design.md#who-reads-the-list): purposes, scales, decor, the theme map, doors, tags). Without the setting the same child's list has 12 names. The child patches nothing.
- [ ] `tests/conftest.py` drops the setting before anything of ours is imported: `$env:EQ_S3D_THEMES = "F:\no\such\folder"; python -m pytest tests/test_theme_files.py tests/test_room_purposes.py -q -n 2` passes, and so does the same with `-n 0`; without the conftest lines the first fails at collection with a `ThemeError` (say so in the commit body). Clear the variable after.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_theme_files.py tests/test_add_theme.py tests/test_server.py -q -n 0` passes: the tests that set the setting themselves (`monkeypatch.setenv`, the child's environment) still see it.
- [ ] `lists.py` (task 1's) is run once more and compared with `before.txt`: every section the same. The commit body gives the last line. The scratch folder `F:\Dev Projects\eq_s3d-scratch\s484\` is then deleted.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result; `git diff master -- tests/conftest.py` shows added lines at the top only. [`archive.md`](../archive.md) "Decisions" says what each test holds, that the suite drops the setting, and anything a reader did with the fixture's row that the design does not say (a finding: tell the lead).
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- No shared build is used and none is added: these tests build no zone. The "add one theme" test is the one that builds.
- The fresh process is the point of test 4: `_WHEN_TEXT` is a tuple made when its module loads, and `themes()` and the list are kept for the process. `monkeypatch.setenv` in the test's own process would change nothing ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- The child's environment is the test's own plus the setting, less `EQ_S3D_PACKS` and `EQ_S3D_TEXTURE_PROVIDER`, as [`tests/test_add_theme.py`](../../../../../../tests/test_add_theme.py) builds it; `cwd` is the checkout's root. One child for all of test 4's checks: importing `server.app` costs seconds.
- Test 1 takes the themes' names from the folder, so it names none itself. It reads `ai/schema.py` as text; a name inside a longer word or a comment about a room type is not a theme in quotes.
- Compare lists as lists. The order is what requirement 3 is about.
- In `tests/conftest.py` the lines go at the very top of the module's code, above the first import of anything of ours, with a comment that says why. Every worker of a parallel run loads `conftest.py`, so each drops it. Don't use a fixture: a fixture runs after test modules are imported, which is after the list is built.
- `conftest.py` is read by every run: add those lines and touch nothing else there.
- A rule-file check that refuses the fixture's row for a reason other than the name (a room type the shipped data lacks, say) needs a better row, not a looser check. No file under `rules/` or `generators/` is edited here.
- If the corpus differs, the cause is not this task (it edits tests only): stop and report.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit; `fullmatch`, not `match` with `^…$`, if a pattern checks a name.

## Result
✔ 5daed3a4 · quick ✔ 6066 passed; gate and full: lead batch
