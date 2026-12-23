# 2 — The 12 theme files and the rule editor's entry

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-477-Req-2](../requirements.md#s-477-req-2) and [S-477-Req-6](../requirements.md#s-477-req-6): one file per theme in `rules/themes/`, holding today's values ([`design.md`](../design.md#the-theme-file)); the family `themes` in `generators/theme_rules.py` and its template `rules/_templates/themes.toml`, so the rule editor lists and checks them ([`design.md`](../design.md#the-state-of-rules)). Nothing in a build reads the files yet. On the step branch `agent/s477`, after task 1. One `Move:` commit.

## Done when
- [ ] `python -c "import ai.themes as t; print([(x.name, x.place) for x in t.themes()])"` prints the 12 names of `VALID_DUNGEON_THEMES` ([`ai/schema.py`](../../../../../../ai/schema.py), line 39) in its order, with places 10 to 120.
- [ ] A test in `tests/test_theme_files.py` holds that order to the list: the shipped themes by `place` are `VALID_DUNGEON_THEMES`. (Step 6 turns it round.)
- [ ] The values are the code's. A script in `F:\Dev Projects\eq_s3d-scratch\s477-2\` compares the files with `_THEME_PALETTES`, `_DISTRICT_PALETTES` and `_TINT_PALETTES` in [`generators/semantics.py`](../../../../../../generators/semantics.py) (lines 1155, 3064, 1190) and with the rows keyed by a theme's name in [`styles/texture_recipes.json`](../../../../../../styles/texture_recipes.json): every colour, every word, which table each theme is in (`colours_hold`), each tint's theme (`tint`), and each row's family and `params` with `==` and with `json.dumps` (so a number's kind and a key's order are held too). It prints 12 themes, 24 colours, 3 tints and 21 rows, and no difference. The commit body gives its output; the script is not committed.
- [ ] `python -m pytest tests/test_rule_registry.py tests/test_rule_templates.py tests/test_rule_schema.py tests/test_rule_forms.py -q -n 0` passes: every theme file belongs to the family `themes` and to no other, and every field the files use is in the template with a type and help.
- [ ] The family's `check` refuses a bad theme file (a colour of four numbers) and a row whose family the recipe file doesn't have: one test of each in `tests/test_theme_files.py`.
- [ ] `python scripts/check_parts.py` passes with `generators.theme_rules` in `[parts.generators]` and no new violation.
- [ ] `git diff --stat master..HEAD` adds only this card's `Owns` to task 1's files.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Write the files from the tables with a scratch script, then read each one: a theme's file is short enough to check by eye.
- A whole number stays whole and a decimal stays a decimal: `0.25`, `1.0`, never `1` for `1.0`. `params` keep the JSON row's key order. A row with no `params` in the JSON has none in the file. No JSON row holds a `null` today.
- Four themes (`war_city`, `warren`, `corrupted_sanctum`, `mine_delve`) have no recipe rows and hold in multi-District zones only; three (`ice_keep`, `lava_forge`, `cave`) have no ceiling row. Don't add a row or a role to make the files even ([`design.md`](../design.md#where-the-plan-and-the-code-differ), points 3, 4 and 6).
- The rows keyed `water`, `ice`, `lava`, `dungeon` and `rock` are not a theme's; they stay in the JSON.
- The rule editor finds a family by reading `generators/` for `RULE_FAMILY` ([`generators/rule_registry.py`](../../../../../../generators/rule_registry.py)); [`generators/pack_rules.py`](../../../../../../generators/pack_rules.py) is the model for an entry whose loader stands below. The entry may import the recipe reader to check a row's family; the loader may not.
- A number field in a template says what its values mean (`marks`); a row's `params` is an open table. If the built form can't describe it, mark the files `text_only` and say so in [`archive.md`](../archive.md) "Decisions".
- Another session has changed the format of `rules/` before. Before you start, `git fetch origin` and `git log --oneline master..origin/master -- rules/ generators/rule_registry.py`; if a format change is there, stop and tell the lead.
- This task edits no file phase 4d or phase 5 holds: the tables and the rows stay where they are until tasks 3 and 4.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit. Delete the scratch folder when done.

## Result
✔ 0b9b5bdd · quick 5995 passed; gate and full: lead batch
