# 2 — Two scripts' written copies take the list

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-484-Req-1](../requirements.md#s-484-req-1) and [S-484-Req-5](../requirements.md#s-484-req-5): `THEMES` in [`scripts/rule_feature_survey.py`](../../../../../../scripts/rule_feature_survey.py) (line 59) and `ARCHETYPES` in [`scripts/sweep_themed_navigability.py`](../../../../../../scripts/sweep_themed_navigability.py) (line 81) are taken from `ai.schema.VALID_DUNGEON_THEMES` instead of written out; both names stay ([`design.md`](../design.md#written-copies)). `scripts/grid_score.py` keeps its own list. On the step branch. One `Move:` commit.

## Done when
- [ ] `git grep -n "wizard_lair" scripts/rule_feature_survey.py scripts/sweep_themed_navigability.py` finds no line of a list of themes (a line of a docstring, an example or a default pair may stay; the commit body names each that does).
- [ ] `python -c "from scripts import rule_feature_survey as r, sweep_themed_navigability as s; from ai.schema import VALID_DUNGEON_THEMES as v; print(type(r.THEMES).__name__, list(r.THEMES) == v, type(s.ARCHETYPES).__name__, s.ARCHETYPES == v, s.BUILT == [a for a in v if a != 'cave'])"` prints `tuple True list True True`.
- [ ] `lists.py` (task 1's, in `F:\Dev Projects\eq_s3d-scratch\s484\`) is run after the edit and compared with a `before.txt` made on this branch before this task's edit: every section the same, the two scripts' lists and `BUILT` among them, in order. The commit body gives the comparison's last line.
- [ ] `python scripts/rule_feature_survey.py --help` and `python scripts/sweep_themed_navigability.py --help` each exit 0, and each `--help` text is the same as before the edit (compare the two outputs; say so in the commit body).
- [ ] `python scripts/heavy.py run -- python -m pytest tests/test_graph_tags.py -q -n 0 -m "not slow and not gate"` passes with no test edited: it imports `THEMES` and `survey_one` from the survey script (lines 406, 414, 666).
- [ ] `python scripts/check_parts.py` passes with no new line under `violations`.
- [ ] `git diff --stat` for the commit names only this card's `Owns` and this card's Result. [`archive.md`](../archive.md) "Decisions" says which copies went and that `scripts/grid_score.py`'s stays, with why.
- [ ] `Move:` commit; `python scripts/heavy.py run -- python scripts/equiv.py check --fast` passes before it, with no re-record; `python scripts/check_commits.py master..HEAD` finds no bad commit.
- [ ] Quick tier: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- Both scripts put the repository on `sys.path` before they import ours (`sys.path.insert(0, str(ROOT))`): the new import goes after that line.
- `THEMES` stays a tuple and `ARCHETYPES` a list, under their names: `tests/test_graph_tags.py` imports `THEMES`, and line 317 of the sweep adds a list to `ARCHETYPES`.
- `BUILT` in the sweep is drawn from by position (`rng.choice(BUILT)`, line 326): its order must be today's. For the shipped themes the list's order is the written copy's; `lists.py` shows it.
- The sweep starts worker processes; each imports the script again and so builds its list again. Keep the import at the module's top, not inside `main`.
- `scripts/grid_score.py` (line 80) is not edited: its list is in another order (`warren` 11th), which is the order of its jobs and of its recorded tables.
- `scripts/material_snapshot.py`, `scripts/quality_sweep.py` and `scripts/texture_gallery.py` already read the list and are not edited.
- This task depends on no other and edits no file another task owns; on the step branch it is still its own commit.
- If the corpus differs, the cause is not this task (no build reads a script): stop and report.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): commit message from a file in your worktree; absolute worktree paths for every edit.

## Result
✔ 37b51e24 · quick ✔ 6066 passed; gate and full: lead batch
