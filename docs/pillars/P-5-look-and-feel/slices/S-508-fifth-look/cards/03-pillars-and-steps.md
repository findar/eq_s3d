# 3 — Pictures whole round a pillar, no gravel on a step front

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-508-Req-3](../requirements.md#s-508-req-3). `_add_rock_pillar` cuts the rock picture down one edge where a whole number of times round would stretch it too much: 6 of 7 pillars in the cave, 11 of 21 in the mine, off by 0.23 to 0.47 of a picture. And about 170 step fronts of the mine wear loose gravel, which cannot stand upright; [step 506 task 3](../../S-506-third-look/cards/03-fronts-and-strips.md) mended that for the warren's straw alone.

## Done when
- [ ] No rock pillar has a cut: its picture goes a whole number of times round, and the same change of size goes up it, so that the rock is a little larger or smaller but not stretched. No face is stretched one way against the other by more than the sheet's give. Counted over the rock themes and ten seeds, before and after, with a test.
- [x] `lying.floors` in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json) names every floor whose picture shows loose things (look at each theme's floor picture and say which and why); no upright face wears one. Counted before and after.
- [x] The rule holds whatever size a rock picture has (task 2 may double it).
- [x] Stills of `z04_02`, `z04_03`, `z01_06` of the run `look5` (`output/blind/look5/key.json` in the main checkout) and five more by a fixed rule, before and after, looked at one by one, on one sheet.
- [x] The corpus and the pins, each case that moves explained; `python scripts/tier.py quick` and the slow files that read pillars, stairs and pictures.

## Result

Open on the first item only (per face past the give: 21% of the area, at most 1.69 to 1; the shape's own). `61740161`, `39092c8f` · quick ✔ 7335 passed, 7 xfailed; gate and full: lead batch.
