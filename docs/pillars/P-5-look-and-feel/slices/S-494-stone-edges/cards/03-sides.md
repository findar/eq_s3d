# 3 — Pit and pool sides

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-494-Req-3](../requirements.md#s-494-req-3), by [the design](../design.md#3-the-sides-of-a-pit).

## Done when
- [ ] In `_add_lava`, a side takes the room's wall material, or its `wall_base` where it has one, and the run goes on round the rim, starting at its sharpest corner. Use `_loop_runs`, or share its arithmetic; don't write it twice.
- [ ] A crack's pieces that open into each other (`kin`) still leave no side between them.
- [ ] New tests: in [`tests/test_lava_pools.py`](../../../../../../tests/test_lava_pools.py), on the forge plans its `specs` fixture already draws, and in [`tests/test_floor_cuts.py`](../../../../../../tests/test_floor_cuts.py), on its hand-made room. The picture is broken at one corner of a rim at most, and no upright face under the floor wears a floor's picture. Both fail on master.
- [ ] `lining.py` (copy it with `lib.py` and `joints3.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\`) over the twelve random zones: no upright face of a cut in a floor picture, from 389 breaks at 1,397 joints. What is left (it also counts faces that are no pit) is named.
- [ ] Before and after pictures of a mine's pit, a lava forge's pool and a tomb's sunken floor, looked at, and described in the commit body.
- [ ] The twelve random zones, built with the change by a copy of `build.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\`, all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A wall's picture has its own scale: use the wall material's `_uv_scale`, not the floor's.
- The steps down into a sunken floor already wear the wall's picture (`_add_sunken_steps`): check that the two meet well.
- Lava lights its sides in the viewer. Judge the pictures by the wall beside them.

## Result
