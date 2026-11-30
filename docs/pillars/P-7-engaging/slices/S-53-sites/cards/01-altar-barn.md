# 1 — The altar, the barn and the survey

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-53-Req-1](../requirements.md#s-53-req-1) and [S-53-Req-2](../requirements.md#s-53-req-2). Give `altar_stone` a
recipe (say which stock Sites it copies: [P-7-29](../../../OPEN.md#p-7-29)'s survey is the reference). Find why a
farmstead's barn is dropped (fit, socket or collision) and fix that cause; fix the survey's split on 1001 and 1004.

## Done when
- [ ] Over wilderness seeds 1-20 at Normal: every farmstead has its barn, and `altar_stone` appears (counts in the
      commit); a test pins both.
- [ ] `python scripts/site_survey.py` reads seeds 1001 and 1004's farmsteads as one each; quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Sites are placed after the ground; they must not change terrain or collision.

## Result
✔ 01f5902 · 4782 passed (full), 750 (gate) · barns 28/28 and altar stones 6 over seeds 1-100; survey splits 74 -> 0 · not looked at in 3D: task 5
