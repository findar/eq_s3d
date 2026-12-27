# 1 — A rock room is never a box

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-505-Req-1](../requirements.md#s-505-req-1). A room takes its geometry from the finish it drew (`rough` 0 to 3, `hewn` 4 to 6, `built` 7 to 10) and its walls' picture from its dungeon's look (`look_finish`) or its theme. So a room can be built as masonry (a rectangle, square corners, level floor and roof) and then wear rock or ice. Eleven of the 90 rock rooms of the second blind look's dungeons are.

## What there is
- [`apply_walls_by_finish`](../../../../../../generators/wall_styles.py) picks the style; `_draw_rooms` draws the outlines; `_apply_look` moves masonry to rock afterwards.
- The rooms, all in `output/blind/look2/zones/` of the main checkout: `lava_forge` 5, 10, 13, 15; `mine_delve` 5; `tomb` 4; `sunken_ruin` 15; `ice_keep` 1, 2, 4, 7. Each plan is the `.spec.json` beside its `.eqg`, with its seed.

## Done when
- [x] A room that will wear raw rock, earth or ice and drew the `built` geometry takes the `hewn` one, with hewn's shapes, floor and roof. One function says what a room's wall will be, and both the choice of geometry and `_apply_look` read it. A plan that names one wall style for every room (`apply_walls`) is left as it is.
- [x] A room of the `built` or `hewn` style whose wall is laid stays byte for byte as it was.
- [x] `tests/test_rock_rooms.py`, plans only: over the twelve themes and three seeds each, no room with a natural wall has a plain rectangle's outline, and rooms with laid walls equal master's. It fails without the change. (A hewn facet room's roof can already be level on master: 10 of 270 sampled.)
- [x] A room with a laid floor under rock walls keeps its floor level (step 493), and the walk passes: every theme, six seeds.
- [x] Before and after stills of `lava_forge` 15, 5 and 13, `ice_keep` 7 and 2 and `sunken_ruin` 15, looked at; the commit body says what you saw.
- [x] The corpus, the room recordings and the byte pins: each case that moves has such a room; no city or wilderness case moves. Recorded in the same commit.
- [x] `python scripts/tier.py quick`.

## Pitfalls
- The outline is drawn from the room's own random stream. A room that changes style may not shift another room's draws.
- A hewn outline holds less floor than a box: read what `apply_features` drops, and say so in the commit body.
- The frame of a doorway goes with the wall (`_unframe`): a rock room keeps a plain doorway.

## Result

✔ 737247cc · quick 7184 passed, 1 failed on a stale test helper, mended and its file rerun; gate and full: lead batch
