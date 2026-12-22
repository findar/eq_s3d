# 5 — Delete the stock import

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The removal, [the plan's steps 6 and 8](../../../../../REARCHITECTURE.md#phase-4b-props-from-asset-packs).

## Done when
- [x] The plan's `grep` for `eq_path_from_env`, `Importer` and `NotImportable` finds nothing; `EQ_PATH` is read only by the write guard and the offline stock-zone tools.
- [x] `python scripts/heavy.py run -- python scripts/equiv.py check` passes with no re-record before and after the deletion.
- [x] The commit message lists every deleted test file and what it guarded; a check that still matters has moved to the fixture pack.
- [ ] `docs/ARCHITECTURE.md`, `docs/GUIDE.md` and the page's words say nothing of stock Props as current.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- `rules/doors/themes.toml` stays if the generated door reads it.
- `scripts/stage.py` and `scripts/topology_rules.py` keep all but their stock paths.

## Result
⚠ 2c6d5983 · quick 5804 passed; corpus 47 of 47 before and after; open: `test_sites_get_their_own_props` (fixture cart), `web/index.html` Decor title, 11 doc links to deleted files (outside Owns); gate and full: lead batch
