# 4 — No empty rock room over 4,000 square units

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-508-Req-4](../requirements.md#s-508-req-4). `room_layouts.LARGE_ROCK_ROOM` is 6,000 square units; a mine's room of 5,186 with nothing in it was marked. Lower the bound to 4,000 with the same rule for what is bare.

## Done when
- [x] The census of [step 507 task 1](../../S-507-fourth-look/cards/01-rock-not-blocks.md) from 4,000 square units up, before and after.
- [x] `python scripts/tier.py gate` clean: the last change of this kind cost first tries in dragon halls and nobody saw it before the gate.
- [x] The corpus, the room recordings and the pins, each case that moves explained; `python scripts/tier.py quick`; six rooms before and after on a sheet.
- [x] The bound and the rule below are the mine's and the cave's own rock alone (the sets under the texture sheet's `raw_rock`); every other theme keeps 6,000 and its rooms byte for byte.
- [x] A room of theirs over 4,000 square units that holds nothing (no pit, pool, crack, island, column, mound, stair or ledge) takes columns or a swell, to the side of the way from door to door; one over 90 u long takes more than one. The marked room (seed 1826322109, `room_2`) holds something: `tests/test_rock_rooms.py`.

## Result

db7618c97 · quick 7349 passed · gate 885 passed, 4 MemoryError that pass alone · slow files 114 passed · corpus 48 of 48 on the merged tree
