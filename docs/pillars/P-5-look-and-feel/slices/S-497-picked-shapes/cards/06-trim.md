# 6 — The picked trim

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-497-Req-3](../requirements.md#s-497-req-3), with the shape recorded in [`archive.md`](../archive.md#decisions).

## Done when
- [ ] One function builds the trim for a corner of any angle a laid room has, inner or outer, given the wall's stone and the heights it stands between. Every wall with a picture band calls it: the bone walls, the shelves, the friezes. It knows nothing of skulls.
- [ ] Where a corner has no room for it (a door within its width), it is left out on that side, and the band ends as a mason would end it: the commit body says how.
- [ ] The rule that eases each wall's picture to a whole number of skulls is gone, and the pictures keep their true size. That is the length easing in `_cap_walls` (`whole`, `per`), not the height easing of `_band_level`, which stays.
- [ ] The trim's numbers and its part are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] `tests/test_wall_bands.py`: its checks "folded round a corner" and "turns a corner between two skulls" hold the old rule, and give way to this one: at every corner a band turns, in a tomb, a temple and a fortress, the trim covers both ends; the walk gate passes; no edge is open. It fails on master.
- [ ] Before and after pictures of the three corners of task 4, looked at, and described in the commit body.
- [ ] One `Behaviour:` commit, the corpus and pins re-recorded; `python scripts/check_commits.py master..HEAD` is clean. Quick tier under the lock; gate and full: lead batch.

## Pitfalls
- The bone wall's sill and cap already turn the corner ([step 487](../../S-487-ossuary-walls/archive.md)): the trim stands between them.
- A trim narrows the walk by its depth: keep it under what the wall's own sill takes.

## Result
Dropped 2026-12-25: the owner wants no trim ([decision 4](../archive.md#decisions)).
