# 7 — The digging races are read from the theme files

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-478-Req-3](../requirements.md#s-478-req-3) and [S-478-Req-5](../requirements.md#s-478-req-5): in [`generators/geometry.py`](../../../../../../generators/geometry.py), `digging_races` (line 254, through `_digging_races`, line 262) takes the races whose home theme's file says `races_dig`, and `PIT_HOME` (line 251) goes ([`design.md`](../design.md#what-reads-the-files)). This is the plan's "one line in `geometry.py`", in a file phase 5 holds. On the step branch, after task 6. One `Move:` commit.

## Done when
- [ ] The lead has said phase 5 lets these lines go: the held-files line of [`AGENTS.md`](../../../../../../AGENTS.md) names this task's lines under step 478. If it does not, don't start; tell the lead, who drops this task or opens the line ([`requirements.md`](../requirements.md#held-files)).
- [ ] `digging_races()` is the same frozen set: `tables.py` (task 2's) run after the edit equals `before.txt`'s line for it. The commit body gives the set.
- [ ] `git grep -n "PIT_HOME" -- "*.py"` finds nothing; `git grep -n "\"warren\"" generators/geometry.py` finds nothing.
- [ ] `python -m pytest tests/test_pit_ramps.py -q -n 0` passes ([`tests/test_pit_ramps.py`](../../../../../../tests/test_pit_ramps.py), line 83, pins the five races) with no test edited.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result; the diff of `generators/geometry.py` touches only the `PIT_HOME` comment, the name, `digging_races` and `_digging_races`.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- `geometry.py` and `generators/shapes/` are phase 5's. Edit the named lines and nothing near them; `generators/shapes/pits.py` changes one word of its docstring (line 6), no code.
- `PIT_HOME` is read in `geometry.py` only (`git grep`), so no name needs to stay for another module. If the grep finds a reader on the day, keep the name and say so.
- `digging_races` reads the `[races]` table of [`rules/topology/themes.toml`](../../../../../../rules/topology/themes.toml), a race to its home theme. That table stays where it is (step 5's kind); only the test of the home's name becomes a test of the home's flag.
- `geometry` is loaded by many modules; `ai.themes` at its top is safe ([`design.md`](../design.md#what-reads-the-files), "Import order"), but check `python -c "import generators.geometry"` and `python -c "import server.app"` first.
- A test that patches `PIT_HOME` or `digging_races` must still reach the reader ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code"). None was found on 2026-12-23.
- If the corpus differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 960f83e0 · quick 6048 passed; gate and full: lead batch
