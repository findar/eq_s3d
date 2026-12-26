# 1 — A collapsed gallery keeps a clean floor

Index entry: [`tasks.md`](../tasks.md) task 1. First of three commits on one branch.

## Goal
[S-500-Req-1](../requirements.md#s-500-req-1). `collapse_covers` in [`generators/covered.py`](../../../../../../generators/covered.py) grows each boulder's box by 14.5 u and then out to the floor's 28 u grid, so a 12 u rock covers up to 84 by 56 u of paving, and the patches join.

## Done when
- [x] `floor_covers` lays no collapse cover. `collapse_covers`, `patch_rect`, `PATCH_REACH` and the `COLLAPSE` cause go, with their lines in `__all__` and the module's docstring. `COLLAPSED` and `DEBRIS` stay: `floor_sources` reads a fallen rock as a place dirt fades from in an abandoned part.
- [x] `tests/test_covered_floors.py`: the test that wants rubble round a collapsed gallery's rocks becomes its opposite, on the same plans: no cover, and the floor's own material on every face. It fails on master.
- [x] A tomb and a mine from the twelve random zones, before and after from the same places, looked at. The mine's floor still shows blue joints after this: that is [task 7's](07-pictures.md).
- [x] The corpus: six cases should move (`dungeon_hewn`, `dungeon_levels`, `outdoor_dungeon_decor`, `rebuild_decor`, `server_dungeon`, `tint_water`); explain any other.
- [x] One `Behaviour:` commit.

## Pitfalls
- A breach's bands and a ruin's use the same `rubble` ground: they stay.

## Result

✔ 0f2cfce6 · quick ✔ 6495 passed (6491 in the run, four pins re-recorded and run again); gate and full: lead batch
