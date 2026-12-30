# 1 — Collapsed galleries show their collapse

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-506-Req-1](../requirements.md#s-506-req-1). A collapsed gallery is a large room whose recipe holds boulders and now and then a pit. Raw rock no longer has boulders ([step 505, decision 4](../../S-505-rock-rooms/archive.md#decisions)), so 15 of 17 in six dungeons stand empty, and they are the pictures the judges marked most. A room that fell in should show it: the floor heaped up where the roof came down, and rock left standing to hold the rest.

## Done when
- [x] A count first, over the twelve themes and ten seeds: rooms over 6,000 square units with no feature, by kind of room. The commit gives it before and after. If another kind stands bare as often, mend it the same way or say why not.
- [x] In raw rock a collapsed gallery gets one to three heaps of the floor against its walls (the mound of step 505 task 7, a slope with no flat top where that reads as fallen rock) and, in the larger ones, one or two pillars of the room's rock. In built halls it keeps what it has, boulders with it.
- [x] Every heap can be walked or walked round; no door, way in or headroom is lost. The gate's rules as they are. A room that can't hold one is named with its cause.
- [x] Stills of six galleries picked by a fixed rule, before and after, looked at one by one, on one sheet: heaps read as fallen ground, not as cones or cut-off stumps.
- [x] The corpus, the room recordings and the pins, each case that moves explained; `python scripts/tier.py quick` and the slow files that read rooms.

## Result

✔ 0be821c15 · quick 7240 passed, 16 failed on tests that read a heap as a platform or held a gallery empty, mended in 2a7c35276 (those two files then 35 passed); gate and full: lead batch
