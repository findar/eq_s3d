# 4 — Accepted pieces first, stand-ins last

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-509-Req-4](../requirements.md#s-509-req-4). With no setting, a build that asks for decorations reads `painted_props`, then `made_props` (webs, rocks, crystals), then the fixture pack for the kinds neither has.

## What there is
A build reads the fixture pack alone (`builder.pack_folders`), and every model of a kind is as likely as the next, so a stand-in would stand among the accepted pieces.

## Done when
- [x] A kind that an earlier pack has, for the set a room asks for, is never filled from a later one. Said where a model is chosen, not by deleting stand-ins.
- [x] `EQ_S3D_PACKS` still names the packs itself when it is set, and the corpus still builds as its cases say.
- [x] An undecorated build loads no model and its bytes are the same.
- [x] The page's download holds the packs; its size before and after is in the commit.
- [x] Over the twelve themes at seeds 1 to 3, `decor=normal`: how many pieces come from each pack, by kind, in the commit.

## Pitfalls
- Walk fails and blocked doors stay 0: the accepted pieces have other sizes than the stand-ins.

## Result
✔ c23ec98b6 · 1117 passed
