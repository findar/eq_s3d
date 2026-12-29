# 4 — The picked mouth

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-505-Req-2](../requirements.md#s-505-req-2): the mouth picked in [task 3](03-pick-mouth.md), **d with the room's light**, on every bare rock mouth that can take it. It is the default, with no setting.

## The shape
Read off the trial, branch `agent/s505mouths` (`generators/mesh/passage/trial_mouth.py`, never merged), and its sheet.

- **Open to the roof.** The passage's sides run up to the room's roof, and its own roof slopes down to the passage's height over 10 to 15 u behind the wall. A room over about 2.2 passage heights gets a tall uneven gap in place of the open roof.
- **One side flares:** one jamb runs out 6 to 9 u along the wall, the other 1 to 3 u.
- **The room's own rock and light** go 6 to 8 u in before the dark rock starts.
- **Where the wall beside the door has no room for the flare** (21 of 107 mouths in the trial), the same mouth without it (the trial's `a light`). Where that can't stand either, today's cut corners.
- No thin pointed face at a jamb, and no tent over the gap in a tall room: the sheet shows both, in d's middle picture and a's right one.
- The walked opening is nowhere narrower or lower than today's.

## How
The trial cuts finished faces and lays them again, which is slow and leaves hairs. Here the mouth's outline is known before the room's wall is laid: `room_mouths` and `mouth_strips` say it, the wall opens to it, and the passage is laid from it. One function says a mouth's shape; the wall, the passage and the walk gate all read it. No layout, route or door moves.

## Done when
- [x] In the trial's three dungeons (cave, ice keep, lava forge of the second blind look, seeds in `output/blind/look2/zones/*/*.spec.json`) at least 80 of the 107 mouths take a new shape, and the commit says why each of the others doesn't.
- [x] A test over real builds: a new mouth's opening holds the old one, its roof is at the room's roof where the room is low enough, its first 6 u wear the room's material, and the same seed gives the same mouth.
- [x] A test that a framed, breached, hidden, laid or bridged doorway, and one off the room's floor, is as it was.
- [x] No gap and nothing to see out through: the walk gate and the checks for gaps pass over the twelve themes at three seeds, and in the three dungeons.
- [x] Triangles rise by no more than 7% in the three dungeons.
- [x] The three places of the trial's sheet, drawn again beside the picked pictures, and six more mouths picked by a fixed rule, looked at one by one.
- [x] The corpus, the room recordings and the pins re-recorded in the `Behaviour:` commit, which says which changed. No dungeon without a bare rock mouth moves, nor any city or wilderness.
- [x] `python scripts/tier.py quick`, and `-n 0` the slow files [`docs/LESSONS.md`](../../../../../LESSONS.md) names for a branch that changes passages.

## Pitfalls
- Another room may lie over the passage: the raised roof stays under it.
- Two mouths of a short passage share its length: neither takes more than half.
- `keep_roof_picture`, `cut_corners` and the passage frames run after the passage is laid and read its faces.
- The outline's collar round a door (`generators/outline.py`) must hold the flare, or the wall has nowhere to stand.

## Result
✔ 6ed0d4504 · 80 of 107 new · quick ✔ 7216 passed; gate and full: lead batch
