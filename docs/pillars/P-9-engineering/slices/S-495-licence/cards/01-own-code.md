# 1 — Our own code, all of it

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-495-Req-1](../requirements.md#s-495-req-1). The placing code goes, rather than being written again: anyone who has read it would follow it, only two finished surveys use it, and what they measured is in the rules already.

## Done when
- [ ] [`core/terrain_dat.py`](../../../../../../core/terrain_dat.py) reads a zone's grid, heights, holes, layers, areas and object lists, and places no object: `Placement`, `EqtzZone.placements`, `EqtzZone.height_at`, their turn helpers and `_DEG` are gone. The docstring says what is left out, and that whoever needs it again works it out from the file's own fields and a stock zone, not from another program.
- [ ] [`scripts/stair_survey.py`](../../../../../../scripts/stair_survey.py) and [`scripts/ladder_survey.py`](../../../../../../scripts/ladder_survey.py) still run. On a zone of that format they read the terrain and print one line that its placed objects are not read. No number either script has recorded in the repository changes.
- [ ] `tests/test_terrain_dat.py` loses only the tests of what is gone. Any other test that needed it is named in the commit body.
- [ ] In `tests/test_sqlexport.py`, `_eqemu_heading` is worked out from the one fact [`docs/LESSONS.md`](../../../../../LESSONS.md) records: 512 to a full turn, 0 faces the server's +y and 128 its +x. One `atan2`, no branches. Its tests pass unchanged.
- [ ] `generators/field/noise.py` says where the constants of `_hash3` are published (<https://stackoverflow.com/a/37221804>), and [`CREDITS.md`](../../../../../../CREDITS.md) has a row for it. The code doesn't change.
- [ ] `git grep -n -i "ported\|LoadV2\|height_at"` over the Python files lists nothing that follows the server's code; what it does list is named in the commit body.
- [ ] Lint exits 0, and `python scripts/check_parts.py` passes.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- Don't open the server's code, or an older version of these functions, while writing the new heading function.
- The three other readers ([`core/pfs.py`](../../../../../../core/pfs.py), [`core/ter.py`](../../../../../../core/ter.py), [`core/zon.py`](../../../../../../core/zon.py)) were compared line by line and share only facts: leave them alone.

## Result
