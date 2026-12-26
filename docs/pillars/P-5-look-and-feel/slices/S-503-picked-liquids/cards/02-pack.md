# 2 — The three liquids in the pack

Index entry: [`tasks.md`](../tasks.md) task 2. The art pipeline's session does it, on a branch the lead makes once [task 1](01-name-and-size.md) is in.

## Goal
[S-503-Req-1](../requirements.md#s-503-req-1) and [S-503-Req-3](../requirements.md#s-503-req-3).

## Done when
- [x] `packs/painted_all/` has `liquid_lava` (16 frames, 220 ms), `liquid_dark_water` (8 frames, 260 ms) and `liquid_slime` (8 frames, 240 ms), each with `repeat = 40`, their entries in `ledger.json` and the count in `SOURCE.md`.
- [x] `liquid_dark_water_fall`: the same water running down a shaft, made from the accepted one, so that it reads as one water where the two meet. It runs down and loops with no jump. Accepted on 2026-12-25 ([decision 3](../archive.md#decisions)): the picture the owner saw, unchanged.
- [x] `python scripts/check_pack.py packs/painted_all` and `python scripts/pack_ledger.py packs/painted_all` find nothing wrong, stale or unasked.
- [x] Stills from the same places before and after, looked at: the judged forge (graph layout, 16 rooms, seed 1787743069), a mine or cave with a pool and a water column, and a fortress, tomb or ice keep with a slime pool. Then the forge in the web page, where the lava moves.
- [x] One `Behaviour:` commit. The corpus cases that move are those with one of the three liquids: pictures, and the texture coordinates of the liquid's own faces. Any other change is a bug.
- [x] The wheel is under its limit (`python scripts/check_install.py`), and the quick tier runs once, under the lock.

## Pitfalls
- A water column draws its picture 1 / 0.35 times as tall as wide (`COLUMN_STREAK`, `generators/shafts.py`): at `repeat = 40` one repeat is 40 u wide and 114 u tall, so a loop that moves 19 u a second on a square picture falls at 55.
- `release` empties the folder it writes to: release to a folder of its own and copy over.
- A liquid's name in the brief changes with task 1 (`liquid_dark_water`, not `liquid_water`), so its fingerprint in the pipeline's ledger is taken again.

## Result
✔ `faafca14` · quick ✔ 6570 passed; gate and full: lead batch
