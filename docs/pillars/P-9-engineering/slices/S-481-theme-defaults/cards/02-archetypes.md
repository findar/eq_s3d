# 2 — The Archetype tables take the default when `semantics` loads

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-481-Req-2](../requirements.md#s-481-req-2) and [S-481-Req-5](../requirements.md#s-481-req-5): in [`generators/semantics.py`](../../../../../../generators/semantics.py), `DEFAULT_ARCHETYPE` (line 242) is read from the purposes file's `default`, and `ARCHETYPES` (line 236) gains, under its own name, each theme that has a file and no purposes table ([`design.md`](../design.md#what-reads-it)). The names stay. On the step branch, after task 1. One `Move:` commit.

## Done when
- [ ] `git grep -nE "DEFAULT_ARCHETYPE = \"" generators/semantics.py` finds nothing, and `python -c "from generators import semantics as s; print(s.DEFAULT_ARCHETYPE, len(s.ARCHETYPES), list(s.ARCHETYPES)[-1])"` prints `fortress 12 cave`.
- [ ] The tables are the same. `tables.py` (task 1's) is run after the edit and compared with `before.txt`: every section the same, `list(ARCHETYPES)`, `PURPOSES` and `dais_odds` among them. The commit body gives the comparison's last line.
- [ ] A theme with a file and no table has its own Archetype, whichever module loads first. With `EQ_S3D_THEMES` naming a folder that holds a copy of [`tests/fixtures/themes/made_up.toml`](../../../../../../tests/fixtures/themes/made_up.toml), each of `python -c "import generators.districts as d, generators.semantics as s; a = s.ARCHETYPES['made_up']; print(a.name, a.climax_type, list(s.ARCHETYPES)[-1], 'made_up' in d.COMPATIBLE['fortress'], d.COMPATIBLE['made_up'])"` and the same with the two imports the other way round prints `made_up throne made_up True ('fortress',)`. The commit body gives both lines.
- [ ] The commit body lists every reader of `ARCHETYPES` and `DEFAULT_ARCHETYPE` (`git grep -n "ARCHETYPES\|DEFAULT_ARCHETYPE" -- "*.py"`) with what it does with the order or the size ([`design.md`](../design.md#risks), risks 1 to 3), and says whether anything reads `_THEME_KIND_TYPES` ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 8).
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_room_purposes.py tests/test_district_plan.py tests/test_district_purposes.py tests/test_district_light.py tests/test_ladder_model.py tests/test_cave_purpose.py tests/test_graph_layout_plan.py -q -n 0` passes with no test edited but one new test in `tests/test_room_purposes.py`: the helper that builds the Archetypes, given the file's tables, a default and a name with no table, gives that name the default's Archetype under its own name, after the file's own, and gives nothing for a name that has a table.
- [ ] Import order: `python -c "import generators.semantics"`, `python -c "import generators.districts"`, `python -c "import ai.expand"`, `python -c "import generators.layout"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python scripts/check_parts.py` passes with no new line under `violations`.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- The added Archetypes are made in the module's body, right where `ARCHETYPES` is built, not by a later call: `generators.districts` builds `COMPATIBLE` from `ARCHETYPES` when it loads and leaves out a pair with an end that has none ([step 478 archive](../../S-478-theme-flags/archive.md#decisions), decision 22).
- The file's tables come first, in the file's order; the added themes after, in `place` order. `dais_odds` in `generators/room_layouts.py` (line 1538) sums over `list(ARCHETYPES)`: for the shipped themes the order must be today's.
- The Archetype's `name` is the theme's own, not the default's: `label_rooms` (line 928) writes it to the spec ([step 476 archive](../../S-476-add-theme-test/archive.md#decisions), decision 6).
- The three fallbacks (lines 267, 925, 3227) are not edited: a name that is no theme at all still becomes the default by name. A zone with no theme is built as a fortress today and stays one.
- `DEFAULT_ARCHETYPE` keeps its name: `generators/room_layouts.py` (line 1534) imports it, and phase 5 holds that file. Don't edit it.
- The read at import must not raise for a file with no `default`: take the first table then. The full check is `parse_purposes`'s (task 1).
- `ai.themes.themes()` keeps its answer for the process. The new test calls the helper with names given, not the kept ones ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- Edit the four names of this card's `Owns` only. `PURPOSE_LIGHTS` and `_lean_to_purpose` are not this task's: a theme with no light keeps its rooms' own ([`design.md`](../design.md#the-tables-keyed-by-theme), row 10).
- If the corpus differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 1e5a15fe · quick 6060 passed; gate and full: lead batch
