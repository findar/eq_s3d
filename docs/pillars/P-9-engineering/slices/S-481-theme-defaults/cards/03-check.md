# 3 — A check lists the themes that lean on a default

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-481-Req-3](../requirements.md#s-481-req-3): [`generators/theme_rules.py`](../../../../../../generators/theme_rules.py) names each table keyed by theme that a build reads, with what a theme with no row takes, and `leaning()` lists the themes with no row in each; `scripts/theme_defaults.py` (new) prints it; a test pins the shipped answer ([`design.md`](../design.md#the-check)). On the step branch, after task 2. One `Move:` commit.

## Done when
- [ ] `python scripts/theme_defaults.py` exits 0 and prints one line a table, eight tables: purposes, the topology theme map, `[doorways]`, scales `[themes]`, decor `[weights.themes]`, decor layers, decor `[themes]` Sets and lights `[purpose]`. Each line says what no row means and which themes lean on it. For the shipped themes: none for purposes, topology, doorways, scales and lights; `tomb` and `cave` for the decor weights; the other 10 for the decor layers; all 12 for the Sets. The commit body holds the output.
- [ ] With `EQ_S3D_THEMES` naming a folder that holds a copy of [`tests/fixtures/themes/made_up.toml`](../../../../../../tests/fixtures/themes/made_up.toml), the same command lists `made_up` under all eight. The commit body holds that output too.
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_theme_files.py -q -n 0` passes, with two new tests: `leaning()` for the shipped themes is the answer above, table by table; `leaning(names=(...))` with a name that has no row anywhere lists it under every table.
- [ ] Each table's words for "no row" match what its reader does, read in the code: [`design.md`](../design.md#the-tables-keyed-by-theme) rows 1, 2, 4, 6, 7, 8, 9 and 10 name the readers and lines. A row whose reader does something else than the design says is a finding: put it in [`archive.md`](../archive.md) and tell the lead.
- [ ] `python scripts/check_parts.py` passes with no new line under `violations` (the new script is in a part the map allows to import `generators.theme_rules`), and `python scripts/heavy.py run -- python -m pytest tests/test_rule_registry.py -q -n 0` passes.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- `leaning()` reads the rule files plainly with `tomllib`. It imports no reader, so it can't change what one keeps, and it works on a file a reader would refuse.
- It lists; it refuses nothing. Leaning on a default is allowed: that is the step. The test is what holds the shipped themes.
- Leave out the tables no build reads: `[themes]` of [`rules/doors/themes.toml`](../../../../../../rules/doors/themes.toml) and [`rules/zones/stock_zones.toml`](../../../../../../rules/zones/stock_zones.toml). Leave out `[races]` of the topology theme map (keyed by race) and every condition (`themes = [...]`, `when`, `implied_by`): a condition has no row to lack.
- In [`rules/topology/themes.toml`](../../../../../../rules/topology/themes.toml) and [`rules/decor/themes.toml`](../../../../../../rules/decor/themes.toml) the themes are top-level keys beside `default` and `[races]`: don't count those two as themes.
- The themes are `ai.themes.themes()`'s names, not `VALID_DUNGEON_THEMES`: a setting's theme is listed before step 6.
- No rule file and no reader is edited here.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 215dce92 · quick 6060 passed; gate and full: lead batch
