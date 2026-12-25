# 12 — Five roofs for the ice keep

Index entry: [`tasks.md`](../tasks.md) task 12. The art pipeline's session does this in its own repository, `procedural-asset-pipeline`. Nothing changes in this one.

## Goal
[S-500-Req-9](../requirements.md#s-500-req-9): one sheet of five pictures for the material `ice_ceiling`, for the owner to pick from.

## What there is
- Every room and passage of the ice keep has `ice_ceiling` overhead (80 rooms of 80, five seeds). No pack names it, so it takes `ice_wall`'s picture. Nothing else wears `ice_ceiling`.
- The theme's brief has the slot: `python scripts/texture_brief.py --theme ice_keep`. It repeats every 28 units, and its mean colour is (159, 174, 194); the accepted wall's is (160, 176, 196).

## Done when
- [ ] Five candidates that differ in kind, not only in paint. For example: the shallow scoops that melting air leaves in a real ice cave's roof; hard packed snow; clear ice with fine white veins that cross every way; a skin of frost crystals; the wall's own ice, broken and frozen together again.
- [ ] In each, `coh` is at most 0.30 and the mark (`peak` times `coh`) at most 0.10, both from `F:\Dev Projects\eq_s3d-scratch\leadcheck\diag\repeats\measure.py`. The mean colour is within 9 in hue and 20 in lightness of the wall's (Lab), as [task 4](04-sheets.md)'s floors are, and never lighter than the wall.
- [ ] Each tiles both ways, and is judged by eye laid out four by four.
- [ ] One sheet, `output\picks\ice_roof.png` in the main checkout: a row for today's roof and one for each candidate, lettered a to e in large letters; in each row the same three views from where a player stands: a room looked across, the same room looked up in, and a passage. Built once, with the picture swapped in memory ([`analyzer/still.py`](../../S-498-blind-look/cards/01-stills.md)).
- [ ] The report names the one you would pick, and why.

## Pitfalls
- Classic EverQuest pictures are quiet and low in detail. A roof that draws the eye before the walls do is wrong here.
- No icicles or peaks painted on: a flat picture of something that hangs reads as a sticker. Hanging ice is decor.
- Client pictures never go into a sheet or a repository.

## Result
