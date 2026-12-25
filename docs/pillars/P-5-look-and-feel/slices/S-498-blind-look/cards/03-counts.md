# 3 — The counts

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-498-Req-5](../requirements.md#s-498-req-5): the measuring scripts behind [the first look's table of real faults](../../../../../acceptance/RESULTS-2026-12-25-blind.md#faults-that-are-real), as one module.

They are in `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\` (read, don't change), each with the output it gave as `out_<name>.txt`. They ran again on 2026-12-25 with the same output, in 11 to 23 s each.

## Done when
- [x] `analyzer/look_faults.py` counts, for one built zone and its spec, the eight things below. Each function's docstring says what its number means.

| Count | From | On the first look's zones |
|---|---|---|
| Rooms with a laid floor that is bent; rooms with a laid roof that is | `bent.py` | 46; 26 |
| Doorway floors in a wall's picture, of those a player sees underfoot | `sills2.py` | 116 of 420 |
| Doorways in a laid wall with no frame: brick, and set stones, as two columns | `frames.py` | 38; 36 |
| Breaks in the picture between upright faces of a cut (its joints come from `joints3.py`; liquid edges are not counted) | `lining.py` | 389 of 1397 |
| Laid roofs that would fit whole panels and don't start on a wall (not its check of brick courses) | `ceilfit.py` | 23 |
| Carved panels whose shown part misses the carving: the face's place along the picture is more than 0.02 from the place the artist's brief names (`generators.textures.brief.carving`) | new, by `panelpic.py`; `panels.py` counts something else | 43, all in the wizard's lair |
| Rooms with a natural wall under a roof of another rock: the main wall picture is natural and the main roof picture is not `<the wall's set>_ceiling` | new, by `roofcol.py`, which counts nothing | 110 |
| Boulders with upright sides and a flat top: at least 90% of the side faces' area upright (the normal's z under 0.05), and the faces on top all at one height, to 0.05 u | new; `boulders.py` counts every boulder | 51 |

- [x] `python scripts/blind_look.py count --name <run>` prints one row a theme and a total, over the zones that run built, in under 90 s.
- [x] Tried on the first look's zones: copy `F:\Dev Projects\eq_s3d-scratch\evaldraw\base\*` to `output/blind/first/zones/` in your worktree and count that run. Every total is the table's; any that isn't is explained in the commit body. Delete the copy at the end.
- [x] Lint exits 0; `python scripts/check_parts.py` passes. Quick tier under the lock.

## Pitfalls
- This is a count for people to read, not a gate: it refuses no build. The rules that must hold have their own tests in steps 489, 493 and 494.
- `analyzer.look_faults` goes in `[parts.app]` of [`scripts/parts.toml`](../../../../../../scripts/parts.toml): it reads `analyzer.still` and the generators.
- No text in it may be a theme's name (`check_parts.py`): key the panel and grid tables by material (`fortress_ceiling`), not by theme as `ceilfit.py` does.
- [Step 493's task 6](../../S-493-roofs-match-walls/cards/06-roof-grid.md) changes what a whole roof is: a panel is a coffer or a rib bay, within a tenth. Count by the first look's rule here, so the numbers compare.

## Result

✔ be55bba8 · quick 6357 passed, 7 xfailed; gate and full: lead batch
