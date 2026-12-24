# 1 — The list is built from the theme files, and the mark comes off

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-484-Req-1](../requirements.md#s-484-req-1), [S-484-Req-4](../requirements.md#s-484-req-4) and [S-484-Req-5](../requirements.md#s-484-req-5): in [`ai/schema.py`](../../../../../../ai/schema.py), `VALID_DUNGEON_THEMES` (lines 39 to 43) is built from `ai.themes.themes()`, in the files' `place` order, and stays a list under its name ([`design.md`](../design.md#the-source-of-the-list)). In the same commit [`tests/test_add_theme.py`](../../../../../../tests/test_add_theme.py) loses its strict expected-failure mark ([`design.md`](../design.md#the-mark)), and the test in [`tests/test_theme_files.py`](../../../../../../tests/test_theme_files.py) that held the files to the list is turned round. The script that proves this step's moves is written here. On the step branch `agent/s484`. One `Move:` commit.

## Done when
- [ ] `F:\Dev Projects\eq_s3d-scratch\s484\lists.py` writes, as text, each name of [`design.md`](../design.md#no-build-changes)'s table, in order. It is run on this branch before any file is edited: `before.txt`. `python lists.py --compare before.txt <out.txt>` exits 1 unless every section is the same. Neither is committed; both stay in the scratch folder until task 3.
- [ ] `git grep -nE "\"(fortress|war_city|warren|temple|tomb|wizard_lair|corrupted_sanctum|mine_delve|sunken_ruin|lava_forge|ice_keep|cave)\"" ai/schema.py` finds nothing, and `python -c "import ai.schema as s, ai.themes as t; print(type(s.VALID_DUNGEON_THEMES).__name__, len(s.VALID_DUNGEON_THEMES), s.VALID_DUNGEON_THEMES == [x.name for x in t.themes()], s.VALID_DUNGEON_THEMES[0], s.VALID_DUNGEON_THEMES[-1])"` prints `list 12 True fortress cave`.
- [ ] `python lists.py` after the edit, compared with `before.txt`: every section the same. The commit body gives the comparison's last line.
- [ ] With `EQ_S3D_THEMES` naming a folder that holds a copy of [`tests/fixtures/themes/made_up.toml`](../../../../../../tests/fixtures/themes/made_up.toml): `python -c "import ai.schema as s; print(len(s.VALID_DUNGEON_THEMES), s.VALID_DUNGEON_THEMES[-1])"` prints `13 made_up`, and `python -c "from ai.schema import ZonePlan; print(ZonePlan(name='t', zone_type='dungeon', dungeon_theme='made_up').validate().dungeon_theme)"` prints `made_up`. The commit body gives both lines.
- [ ] The mark is off and the test passes as written: `git diff master -- tests/test_add_theme.py` shows the `xfail` mark gone and docstring words changed, and no line of `DRIVER` or of the test's body. `python scripts/heavy.py run -- python -m pytest tests/test_add_theme.py -q -n 0` reports `1 passed`. The commit body gives the driver's last line (`all 6 checks passed`) and the test's time.
- [ ] The made-up theme is named by no code: `git grep -n made_up -- "*.py" "*.toml" "*.json" "*.ts" ":!tests"` finds nothing.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_theme_files.py tests/test_server.py tests/test_rule_schema.py tests/test_room_purposes.py tests/test_district_plan.py tests/test_graph_layout_controls.py -q -n 0` passes. In `tests/test_theme_files.py` the test at line 291 now holds the shipped files' names, by `place`, to `_SHIPPED` (line 407, moved up or shared, not written twice) and the places to 10, 20, ... 120, and holds `VALID_DUNGEON_THEMES` to the files' names; its docstring no longer says step 6 turns it round. No other test file is edited.
- [ ] The commit body lists every read of `VALID_DUNGEON_THEMES` under `ai/`, `generators/`, `server/` and `main.py` (`git grep -n VALID_DUNGEON_THEMES -- ai generators server main.py`) with what it does with the list, and says whether any draws by position ([`design.md`](../design.md#who-reads-the-list)). One that draws is a finding: stop and tell the lead.
- [ ] Import order: `python -c "import ai.schema"`, `python -c "import ai.themes, ai.schema"`, `python -c "import generators.semantics"`, `python -c "import generators.topology.ruleset"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python scripts/check_parts.py` passes with no new line under `violations`.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" (this slice's own entries) says what was settled: how the list is built, that it is a list taken once, what the mark's removal proved.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The mark comes off in this commit, not a later one. The test is `slow`, so the quick tier never runs it: with the list built and the strict mark still on, the quick tier is green and the full run is red.
- Don't edit the driver or add a check to it. The test is the contract and passes as it was written; only the mark and the docstring's words about the expected failure change.
- The list stays a `list`, not a tuple: `tests/test_server.py` (line 951) adds it to a list, and the listing sends it as it is. It stays one object: `server/app.py` (line 604) and the modules that import the name hold that object.
- Edit only the list, the comment above it (lines 36 to 38) and one import in `ai/schema.py`. `VALID_DUNGEON_RACES`, `VALID_ELEMENTAL_TINTS` and the two reads (lines 254, 479) are not this task's.
- `ai/themes.py` imports the standard library only and must keep doing so; it is not edited. Don't import `generators.semantics` or `generators.theme_rules` into `ai/schema.py`: that is a cycle.
- `_SHIPPED` is the one written pin of the shipped themes and their order. Keep it, in one place.
- `themes()` keeps its answer for the process and the setting is read once: set `EQ_S3D_THEMES` before the process starts, never inside it ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- A setting left in your own shell changes what every test sees until task 3: check `$env:EQ_S3D_THEMES` is empty before each test run, and clear it after the two commands that set it.
- No reader of the list is edited here: each takes the built list through its own import. No file phase 5 holds is edited.
- Before you start, `git fetch origin` and `git log --oneline master..origin/master -- rules/ ai/schema.py`: another session has changed the format of `rules/` before. If a change to `rules/themes/` or the list is there, stop and tell the lead.
- If the corpus differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Big files go under `F:\Dev Projects\eq_s3d-scratch\`.

## Result
✔ aed22617 · quick ✔ 6066 passed; gate and full: lead batch
