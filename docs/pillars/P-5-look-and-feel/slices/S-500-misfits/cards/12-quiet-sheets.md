# 12 — Two sheets: the ice keep's ice, and how strong a stone wall is

Index entry: [`tasks.md`](../tasks.md) task 12. The art pipeline's session does this in its own repository, `procedural-asset-pipeline`. Nothing changes in this one.

## Goal
Two sheets the owner can pick from: [S-500-Req-9](../requirements.md#s-500-req-9) and [S-500-Req-10](../requirements.md#s-500-req-10).

## What there is
- Every room and passage of the ice keep has `ice_wall` on its walls and `ice_ceiling` overhead (80 rooms of 80, five seeds). No pack names `ice_ceiling`, so it takes the wall's picture. Nothing else wears either.
- Five roofs were made on 2026-12-25 (`output\picks\ice_roof.png`): melt scoops, packed snow, white veins, frost crystals, broken ice frozen together. The owner finds them good. Their contrast is 5.1 to 6.9 and their fine detail 2.0 to 2.7.
- The pipeline holds laid stone near the top of the real game's range: `aim.at` 0.9 in its `style.json`; rock has 0.5.

## Done when
**The ice keep**
- [x] Five pairs, a to e, that all read as ice on a wall: packed snow; today's wall softened; clouded ice; soft folds that ran down and froze; frost. (Of the first five, each a roof with a wall of the same ice, three misread on a wall: melt scoops as honeycomb, veins as weaving, broken ice as glass.)
- [x] Each wall: contrast 6 to 7.5, fine detail at most 3, today's mean colour, `coh` at most 0.45 and mark (`peak` times `coh`) at most 0.10 (`F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\repeats\measure.py`). No shape on it reads as a peak, a cliff or a far-off glacier.
- [x] `output\picks\ice_keep.png` in the main checkout: a row for today's and one for each pair, with large letters; in each row the same three views from where a player stands: across a room, up in it, along a passage.

**Laid stone**
- [x] `output\picks\wall_strength.png`: rows for today's (contrast 11.6) and for 10.0, 8.7, 7.4, 6.3 and 5.4, lettered a to e; columns a hall of the fortress, one of the temple, and one of the tomb with a bone wall in view. In a row every laid, carved and bone picture in view is changed alike, by refitting the accepted picture; joints keep their stone's hue. Rock and ice stay as they are.

**Both**
- [x] Drawn smoothly, as the client and the web viewer do: each picture enlarged four times (bicubic) before it is drawn, the still drawn at twice its size and averaged down. Nearest-pixel stills look crisper than play.
- [x] The report names the row you would pick on each, and why. If your eye disagrees with the numbers, add a row of your own.

## Pitfalls
- No icicles or peaks painted on: a flat picture of something that hangs reads as a sticker. Hanging ice is decor.
- Client pictures never go into a sheet or a repository.

## Result
✔ 2026-12-25 · both sheets are in the main checkout's `output\picks\`. The ice, a to e: packed snow, today's wall softened, clouded ice, soft folds, frost. One wall misses one limit: softening doesn't turn the marks of today's wall (`coh` 0.61). The stone: middle contrast 11.6 today, then 10.0, 8.7, 7.4, 6.3 and 5.4. The art session would pick d for the ice and b for the stone; the lead d and c.
