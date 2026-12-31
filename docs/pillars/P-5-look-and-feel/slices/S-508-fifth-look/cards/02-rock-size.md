# 2 — Rock pictures the size of a real dungeon's

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-508-Req-2](../requirements.md#s-508-req-2). One rock picture spans 24 u, so a tall cave wall shows 23 to 39 of them at once. Half the wall area of permafrost, the Warrens, Blackburrow and the Hole has pictures of 42 to 70 u.

## Done when
- [x] First a sheet, and no change to a build: the cave's `z04_04`, `z05_01` and the mine's `z01_05` of the run `look5` at 24 (today), 36, 48, 60 and 72 u, the same view each. The owner picks. **Picked: 48 u, in the mine and the cave.**
- [x] The picked size holds for walls, roofs and pillars of raw rock in the mine delve and the cave, by a number in the texture sheet; tunnels, mouths, mounds and shores of the same rock agree with the room's, with no jump where they meet.
- [x] Laid walls, and every theme not named, are the same bytes.
- [x] The corpus and the pins, each case that moves explained; `python scripts/tier.py quick` and the slow files that read pictures (`test_texture_conformance`, `test_texture_sheet`, `test_rock_mouths`).

## Result

✔ 3b55c5a05 · quick 7292 passed, the slow files 196 passed; gate and full: lead batch
