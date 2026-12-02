# 2 — Local moves and their proof

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-121-Req-2](../requirements.md#s-121-req-2). Judge a moving Prop's spots on the room's own floor when the room-only check can prove them, falling back to the whole floor as now; sweep the room-only check over many real cuts (force cuts with dense decor and big Props).

## Done when
- [x] The room-only check against the whole floor over at least 200 real cuts (0 wrong); reroll timings with a moving Prop before and after (3 rounds, fresh server); verdicts identical.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ a1f27079 · room-only check against the whole floor on 3950 judgings (Props drawn 3x, 8 rerolls a room of 5 builds, each with 4 Props pushed 6 u and drawn 1.5x bigger): 1030 real cuts, 0 shown "cuts nothing" wrongly, 1716 shown; reroll of the pinned throne (moves) at once after show and open, 3 fresh-server rounds: 0.74/0.74/0.71 s before, 0.64/0.65/0.67 s after, verdicts identical · quick ✔ 4076 passed; gate and full: lead batch; full ✔ 5806 passed (lead batch `352436d0`)
