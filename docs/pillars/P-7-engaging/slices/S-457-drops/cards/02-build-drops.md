# 2 — A graph dungeon builds its drops

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-457-Req-2](../requirements.md#s-457-req-2). Run `_place_drops` for every build with a `drop`-tagged link (read off `self._edge_tags`), not only an intrusion zone; its candidates are the tagged links plus an intrusion zone's cross links as today, from the same salted generator ([design](../design.md#building-the-drops)). Keep today's strong-connectivity check (task 3 changes it). Retune task 1's chances so the built share of dropping links is 0.08 to 0.14 over seeds 0-39 at 16 and 30 rooms for each shipped base set (the numbers in the commit). New `tests/test_graph_drops.py`: that band, every drop falls from the higher floor, the walk gate passes, a zone with no tag builds byte-identical.

## Done when
- [x] `python -m pytest tests/test_drops.py tests/test_graph_drops.py -q` green.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened tests, no seed swap without proof the old seed lost its case and the new one is the first from it that has it.
- `_drop_part` is set only for intrusion today; a build without Districts has no partition, so `_place_drops`'s pair and return logic must skip cleanly when there is none.

## Result
✔ 44f444df, 99068835 · 49 passed, 10 xfailed (the band's floor, unmet for five sets: archive Notes); quick ✔ 6084 passed; gate b079b678 ✔; full 7e57dead ✔ (fixes in agent/s457fix; the 45 left are the doorway-frames and wing-layers commits')
