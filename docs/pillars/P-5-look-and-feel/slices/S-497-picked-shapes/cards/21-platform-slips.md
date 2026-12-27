# 21 — A platform's cap that stands, and its small slips

Index entry: [`tasks.md`](../tasks.md) task 21.

## Goal
[S-497-Req-7](../requirements.md#s-497-req-7). Strangers looked at twelve fresh dungeons on 2026-12-27. The mark they gave most often for stone in built halls was a platform's top course: seven pictures in four themes, most of them at once, "the joints lean like fallen dominoes". The picture isn't sheared: the whole cap leans out over the waist, so seen along it every upright joint slants. The picked shape stays (sides that lean in under a moulded cap); the cap's face stands.

## Done when
- [x] **The cap.** Between the waist and the top the side goes out over a short slant and then stands upright for the rest of the cap's height, on the outline as today. The cut stones are on the upright part; the slant under it is a plain strip of the same stone with no joints that show as leaning. Three ways are drawn before one is built, in one sheet: the slant a fifth, a third and half of the cap's height, on the temple's, the war city's and the sanctum's judged platforms (`a_04`, `f_10`, `h_10`), beside today's, from the judged point. **The commit is one of its own, the first of the task, and nothing else depends on it**, since the owner sees the sheet and may keep today's.
- [x] A hewn platform, block or step keeps its shape.
- [x] **Blocks' caps** (plinths, `generators/shapes/plinth.py`): the same slant and upright where they lean the same way; and a lip under a course high (0.6 to 0.8 u) doesn't squash a whole course into itself: it shows a slice of a stone's face at the stone's own scale (corrupted sanctum and wizard's lair: 5 to 6 times squashed).
- [x] **The course along the top's edge** keeps its scale when a side is short: it narrows by showing less of the stone, not by squeezing it (sunken ruin: 0.58 u wide at 1.8 u a picture beside 5.4).
- [x] **A side that stands against a wall** doesn't lean in: it goes straight up the wall, so no groove runs along it and the cap ends flush (warren, `room_15`'s stage). It costs no walk and no open edge.
- [x] **The ends of a flight** show whole stones, no doubled joint at the outer corner (`_ends`).
- [x] **A pillar's sloping foot** shows its stones at one size on wide and narrow sides (wizard's lair: one stone over 5.3 u and over 3.2 u; `_stone_layer` in `generators/mesh/features.py`): each side takes as many whole stones as its width asks for.
- [x] **Raw rock** runs on over a hewn platform's waist and cap with no hard line between the two bands, as over a pillar ([S-494/11](../../S-494-stone-edges/tasks.md)); its picture is measured along the slope, not by height.
- [x] `tests/test_platforms.py`, `test_plinths` and `test_pillars` hold each of these by a rule read from the faces, and each new test fails on master.
- [x] Each judged place is drawn before and after and looked at, and one platform with a throne, one stage from wall to wall and one in each hewn theme.
- [x] The outline, the heights and the steps are the layout's as today: the corpus differs only in faces of platforms, blocks, steps and pillars' feet. The walk over 36 dungeons as before. One recording, in the last `Behaviour:` commit, after merging master and only on the lead's word. The quick tier passes whole on the final code.

## Pitfalls
- The steps run back to meet the leaning side (`LEAN`, `HEWN_REACH`): with the waist unchanged they still do. Look at the top step under the cap.
- A triangle more a corner is fine; count them.
- [Task 12's](12-platform.md) and [task 19's](19-pillar.md) pitfalls hold.

## Result
✔ ba882809 · quick 7161 passed, five slow files 95 passed; gate and full: lead batch
