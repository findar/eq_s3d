# 7 — Skulls sized to the player

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
On the first look at the bone rooms the wall of skulls failed: its skulls stood 3.1 to 4.3 u tall beside a player of about 6 u, and read as giants'. The shelves' skulls, 3.0 u, read best. The owner picked new sizes from a sheet drawn to scale beside a player: the wall of skulls at 1.7 to 2.1 u, and the skulls of the stacked wall (3.5 u) and the mortar wall (4.1 u) down to the shelves' size.

## Done when
- [ ] `python -m pytest tests/test_texture_structure.py tests/test_texture_sheet.py tests/test_crafted_painters.py -q` passes: no skull on a bone wall is taller than half a player, and the wall of skulls' are about a third.
- [ ] The sizes are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) (`ossuary`), and the stacked and mortar walls read the shelves' size, so the three can't drift apart.
- [ ] One `Behaviour:` commit names the builds it moved and why; the gallery is regenerated; `python scripts/material_snapshot.py --check` is clean.
- [ ] Every slow test that pins a tomb build passes, run by name; quick tier on the tip after master is merged in; gate and full: lead batch.
- [ ] Look 487.1 in [`docs/acceptance/LOOKS.md`](../../../../../acceptance/LOOKS.md) asks about the new sizes.

## Pitfalls
- Three branches move the same recordings. Record once, after `agent/s483frame` is merged and master is merged in.
- The three walls' accepted pictures go stale with this; the pack update follows the merge.

## Result
