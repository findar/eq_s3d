# 7 — Delete the old paths

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
What nothing reads any more goes, in its own commit so it can be reverted alone: the old packing in `EqgZone`, the gate's archive readers a script doesn't need, and the recorded import violations that went with them.

## Done when
- [ ] The full list passes with no re-record before and after.
- [ ] `python scripts/check_parts.py --write` drops lines and adds none.
- [ ] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `ZoneBuilder._build_zon` goes here, once tasks 5 and 6 stop calling it. `tests/test_properties_core.py` calls it and `tests/test_wilderness_water.py` imports `_REGION_PREFIX`.
- `scripts/ladder_test_zone.py` builds an archive itself: move it to the exporter first.
- Old saved versions must still load and rebuild.

## Result
—
