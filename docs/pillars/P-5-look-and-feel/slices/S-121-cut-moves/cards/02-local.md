# 2 — Local moves and their proof

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-121-Req-2](../requirements.md#s-121-req-2). Judge a moving Prop's spots on the room's own floor when the room-only check can prove them, falling back to the whole floor as now; sweep the room-only check over many real cuts (force cuts with dense decor and big Props).

## Done when
- [ ] The room-only check against the whole floor over at least 200 real cuts (0 wrong); reroll timings with a moving Prop before and after (3 rounds, fresh server); verdicts identical.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
