# 5 — A fresh session checks the phase

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
A session that did none of the work checks [phase 4c's "Done when"](../../../../../REARCHITECTURE.md#phase-4c-texture-sheets-from-packs) itself, over `rearch-phase-4c-start..master`.

## Done when
- [x] Each clause has its command and result in [`archive.md`](../archive.md) "Notes":
  - the full corpus with no re-record: `python scripts/heavy.py run -- python scripts/equiv.py check`;
  - `grep -n "LIBRARY_DIR\|kenney" generators/textures/*.py` finds nothing;
  - `python scripts/check_pack.py` fails a sheet whose image is the wrong size for its slot;
  - `python -m pytest tests/test_pack_sheet_build.py -q` passes;
  - the Pages smoke passes (the Pages workflow on GitHub);
  - `python scripts/check_commits.py rearch-phase-4c-start..master` finds no bad commit;
  - build time: `python scripts/heavy.py run -- python scripts/equiv.py check --fast`, against the time recorded.
- [x] The batch gate and full runs are green, or their failures are the known ones.

## Pitfalls
- Try sheet packs the tests don't have, written from numbers in the scratch folder: one that fills a whole theme from the brief's `pack.toml`, a broken one (each fault), one beside a pack of Props only (no texture changes), and a liquid with frames loaded in the page's preview.
- Read the Move's diff for a rule that reads the manifest differently from the old table but that no corpus case reaches.

## Result
✔ 3102cdbf · every clause holds; batch gate 887 passed, full 8252 passed with the known timing test and one install-only test fixed
