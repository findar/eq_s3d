# 1 — The loader takes what a theme has

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-478-Req-1](../requirements.md#s-478-req-1) and [S-478-Req-5](../requirements.md#s-478-req-5): [`ai/themes.py`](../../../../../../ai/themes.py) takes the fields of [`design.md`](../design.md#the-theme-file) and refuses what [`design.md`](../design.md#the-loader) lists; the rule editor's template describes each, and its check covers what the loader leaves to it. No shipped file has a new field yet and no reader reads one, so no build can change. On the step branch `agent/s478`. One `Move:` commit.

## Done when
- [ ] `python -c "import ai.themes as t; x = t.themes()[0]; print(x.islands, x.lava, x.sump_slime, x.torchlit, x.dug, x.races_dig, x.profile, x.wood, x.beside, x.against, x.pools)"` prints `False False False True False False None None () () ()`.
- [ ] `python -m pytest tests/test_theme_files.py -q -n 0` passes. Its new tests: a file with every new field loads with its values (a wood's colour and a pool's chance keep their kind); each bad file of the design's list is refused with the file and the field in the message (add the cases to the parametrised test at line 162); the step 476 fixture still loads unchanged.
- [ ] `[liquids]` takes `water` and `slime` only: a test gives it a third kind and gets a `ThemeError` naming `liquids.<kind>`.
- [ ] The family's check refuses a look that is no painted liquid, a `painter` that is neither `planks` nor a Site material, a `profile` that is no style profile and a pool whose `room` is no room type: one case each in the parametrised test at line 244.
- [ ] `python -m pytest tests/test_rule_registry.py tests/test_rule_templates.py tests/test_rule_schema.py tests/test_rule_forms.py -q -n 0` passes: every new field is in [`rules/_templates/themes.toml`](../../../../../../rules/_templates/themes.toml) with a type and help.
- [ ] `python scripts/check_parts.py` passes with no new line under `violations`.
- [ ] `git diff --stat master..HEAD` names only this card's `Owns` and this slice's docs.
- [ ] [`archive.md`](../archive.md) "Decisions" says what was settled: the new names on `Theme`, what the loader refuses, what it leaves to the rule editor's check, and that `[liquids]` is now a closed list.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The loader is in the `model` part: the standard library only. Not `generators.textures.recipes` for the looks, not `generators.zone_types` for the profiles ([step 477 archive](../../S-477-theme-files/archive.md#decisions), decisions 3 and 4). Those checks go in [`generators/theme_rules.py`](../../../../../../generators/theme_rules.py).
- A true or false is a `bool`; a whole number is not one, and `_whole` already refuses a `bool` as a number. Don't take `1` for `true`.
- `torchlit` is the one flag whose absent value is true.
- A name in `beside` or `against` is not checked against the list of themes: a file in one folder may name a theme in another, and the list is `ai/schema.py`'s until step 6.
- Keep `chance` as TOML gives it (`0.3`); keep a wood's `rgb` as whole numbers and hand it out as a tuple.
- The template has a `bool` type and a `names` type; use them as the other templates under `rules/_templates/` do. A number field says what its values mean (`marks`).
- `themes()` keeps its answer for the process. A test that wants its own files calls `load_theme` or `load_themes` ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- Validate a name with `fullmatch` ([`docs/LESSONS.md`](../../../../../LESSONS.md), "Use `fullmatch`").
- Before you start, `git fetch origin` and `git log --oneline master..origin/master -- rules/ generators/rule_registry.py`: another session has changed the format of `rules/` before. If a format change is there, stop and tell the lead.
- No reader is edited here: the tables stay where they are until tasks 3 to 7.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 0f3d69fc · quick 6042 passed (1 failed in the run, `tests/test_server.py::test_version_reports_loaded_build`, and passes alone); gate and full: lead batch
