# 2 — The crystal grotto

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-62-Req-2](../requirements.md#s-62-req-2). Give each cave District its boss (a crystal grotto where the theme has
one) and keep a grotto off dead ends; seed 1840275513 is the known case.

## Done when
- [x] Over districted cave seeds 1-40 (and 1840275513), each cave District has a boss and no grotto is a dead end
      (counts in the commit); a test pins it.
- [x] Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 54 changed the District condition draw ([step 54](../../S-54-district-purpose/tasks.md)).

## Result
✔ d6de7892 · quick ✔ 3591, gate ✔ 750; full: lead batch. 246 cave Districts: boss not a grotto 95 → 0, stray grottos 37 → 0
