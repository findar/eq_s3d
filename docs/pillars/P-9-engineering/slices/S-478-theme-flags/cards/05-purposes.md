# 5 — The pairs of Purposes, the dug themes and the profile are read from the theme files

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-478-Req-3](../requirements.md#s-478-req-3) and [S-478-Req-5](../requirements.md#s-478-req-5): in [`generators/districts.py`](../../../../../../generators/districts.py), `_NEXT_PAIRS` (line 614) and `_CONTRAST_PAIRS` (line 629) are built from the files' `beside` and `against`; in [`ai/expand.py`](../../../../../../ai/expand.py), `_DUG` (line 330) and `PURPOSE_PROFILE` (line 238) from `dug` and `profile` ([`design.md`](../design.md#what-reads-the-files)). `COMPATIBLE`, `CONTRASTS`, `PURPOSES` and the two names in `ai/expand.py` stay. On the step branch, after task 4. One `Move:` commit.

## Done when
- [ ] The tables are the same. `tables.py` (task 2's) is run after the edit: `COMPATIBLE`, `CONTRASTS` and `PURPOSES` equal `before.txt`'s with `==`, and `list(COMPATIBLE)` and `list(CONTRASTS)` are in the same order; `_DUG` is the same set and `PURPOSE_PROFILE` the same dict. The commit body says so.
- [ ] The commit body lists every reader of the five names (`git grep -n "COMPATIBLE\|CONTRASTS\|_DUG\b\|PURPOSE_PROFILE\|_NEXT_PAIRS\|_CONTRAST_PAIRS" -- "*.py"`) with what it does with the order ([`design.md`](../design.md#key-order-readers)). `rng.choice` in `layout_proposals` ([`ai/expand.py`](../../../../../../ai/expand.py), line 324) draws from a row: say why the row is in the same order (it is sorted by `_table`).
- [ ] `git grep -nE "\"(fortress|war_city|warren|temple|tomb|wizard_lair|corrupted_sanctum|mine_delve|sunken_ruin|lava_forge|ice_keep|cave)\"" generators/districts.py ai/expand.py` finds nothing.
- [ ] A pair with an end that has no Archetype is left out, with no error ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 7): `python -c` with `EQ_S3D_THEMES` naming a folder that holds a copy of the step 476 fixture with `beside = ["fortress"]` added imports `generators.districts` and prints `COMPATIBLE["fortress"]` equal to today's. The commit body gives the line.
- [ ] Import order: `python -c "import ai.expand"`, `python -c "import generators.districts"`, `python -c "import generators.layout"`, `python -c "import generators.builder"`, `python -c "import server.app"` and `python -c "import main"` each exit 0.
- [ ] `python -m pytest tests/test_district_purposes.py tests/test_district_plan.py tests/test_intrusion.py tests/test_cave_profile.py -q -n 0` passes with no test edited.
- [ ] `python scripts/check_parts.py` passes with no new violation.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A pair holds when either file names it; the shipped files name each on both sides, so build each pair once. `_table` (line 645) sorts each row, and its keys follow `semantics.ARCHETYPES`: keep both, so the dicts come out equal, keys and rows.
- `_table` indexes `out[a]` and would raise `KeyError` for a name with no Archetype. Leave such a pair out; step 5 gives a new theme its Archetype and the pair joins then.
- [`tests/test_cave_profile.py`](../../../../../../tests/test_cave_profile.py) (lines 56, 85, 112) patches `expand.PURPOSE_PROFILE` to an empty dict. `purpose_profile` (line 258) must still read the module's name at call time; the test fails without that, which is the proof ([`docs/LESSONS.md`](../../../../../LESSONS.md), "A move out of `geometry` stops a test's patch reaching the moved code").
- `ai/expand.py` is not in phase 4d's own held list; this step holds it while it runs ([`requirements.md`](../requirements.md#held-files)). Edit the two tables only.
- `STYLE_PROFILE` in `generators/zone_types.py` maps a zone type to a profile and is not a name test.
- `PROFILE_RUN_FACTOR`, `JITTER_PROFILES` and `HALL_RUN_SLOPE` in [`generators/layout.py`](../../../../../../generators/layout.py) are keyed by a style profile, not a theme: not this task's, and not this step's ([`design.md`](../design.md#where-the-plan-and-the-code-differ), point 8).
- If the corpus differs and the cause is not a slip in the move, stop and report: no re-record, no `Behaviour:` commit.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 11911f0f · quick 6047 passed; gate and full: lead batch
