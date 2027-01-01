# 5 — What a warren holds

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-509-Req-5](../requirements.md#s-509-req-5). A warren's rooms look lived in by what lives there.

## What there is
The pipeline's `docs/PROPS_THEMES.md`, "What eq_s3d does not yet place in a warren", lists what our rules leave out.

## Done when
- [x] The set `warren` is known, and a warren's rooms take it; a goblin's warren takes both it and `goblin`.
- [x] Cages, baskets, totems (`tiki`) and hides on walls (`trophy`) each have a line of their own in a warren layer under `rules/decor/layers/`, in the rooms they suit. Over seeds 1 to 10 every one of the 20 warren kinds is placed, and no kind is over a fifth of a warren's pieces but lights and bones.
- [x] A throne stands on a seat as wide as itself, or on the floor.
- [x] Counts a room stay in stock's band ([`rules/decor/rooms.toml`](../../../../../../rules/decor/rooms.toml), head): 2.9 to 6.8 at Normal.
- [x] The walk gate passes at seeds 1 to 20 for kobold, goblin, human and ogre; nothing hangs in the air or stands in a wall.
- [x] Ten rooms looked at, stills in one sheet.

## Pitfalls
- Other themes keep their bytes.

## Result
✔ 05ddf9e88 · 5594 passed
