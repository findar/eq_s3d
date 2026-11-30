# 1 — The condition draw and the District field

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-54-Req-1](../requirements.md#s-54-req-1) and [S-54-Req-2](../requirements.md#s-54-req-2). Read how the condition
is drawn and why `ruined` is unreachable; fix the draw so each condition can appear (say the odds in the commit).
Make `layout.rooms.<id>.district` carry the room's District.

## Done when
- [x] Over districted seeds 1-40, every condition appears and a repeated Purpose isn't always alternating (counts in
      the commit); a test pins `ruined` appearing.
- [x] A test checks `layout.rooms.<id>.district == rooms[*].district` on a districted build; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Conditions change looks only; geometry and collision stay the same where the condition is unchanged.

## Result
✔ ac847b9, 4823d08 · quick 3478 passed; ruined 14/116 Districts (sequential, seeds 1-40), layout District mismatches 402 → 0 · not looked at in 3D
