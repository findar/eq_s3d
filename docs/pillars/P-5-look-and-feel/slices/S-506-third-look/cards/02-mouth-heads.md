# 2 — Level heads and whole jambs at tunnel mouths

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-506-Req-2](../requirements.md#s-506-req-2). The mouths of [step 505 task 4](../../S-505-rock-rooms/cards/04-mouth.md) are the picked shape: open to the roof, one side flared. Where the room's roof stands higher or slopes, the gap over the mouth is closed with large slanted triangles: a steep hood in the ceiling's picture beside the wall's, a lintel whose ends differ by up to 6 u over 18, a jamb that runs from 9.7 u to a point. The card asked for none of these.

## Done when
- [x] A count in a script that takes about a minute, over the six rock and ruin themes and ten seeds: at each mouth, faces in the ceiling's picture within 30 degrees of plumb, heads whose two ends differ by more than 2 u, and jamb faces that narrow to a point. Given before and after in the commit, and kept as a test over a few seeds.
- [x] A head is level or follows the room's roof without a step; what stands upright over a mouth wears the wall's picture; a jamb keeps a width of at least 2 u to its head. Where a mouth can't have that, it keeps the cut-corner doorway, and the commit says how many do.
- [x] At least 70 of 107 mouths in the three dungeons of step 505 task 4 are still the new shape (80 now); if fewer, stop and report.
- [x] No gap, no place that sees out: the 280 builds of [step 505 task 11](../../S-505-rock-rooms/cards/11-pinned-seeds.md) refuse none.
- [x] Stills of the three marked mouths (ice keep of the run `look3`, `output/blind/look3/key.json` in the main checkout: `z05_06`, `z05_08`, `z11_03`) and of five more by a fixed rule, before and after, looked at one by one, on one sheet.
- [x] The corpus, the room recordings and the pins, each case that moves explained; `python scripts/tier.py quick` and the slow files that read mouths and walls.

## Result
✔ 20ce09bb6 · three counts 0 over 1099 mouths, 80 of 107 new, 0 of 280 refused · quick ✔ 7249 passed, ten slow files 220 passed; gate and full: lead batch
