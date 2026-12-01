# 2 — Zone sizes and the unbacked approach

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-66-Req-2](../requirements.md#s-66-req-2). Give Small and Medium human hosts different zone sizes again without
reopening step 42's gap, and close the gap on an unbacked approach (build one on purpose to show it).

## Done when
- [x] A test finds each Size's zone size distinct; a test builds an unbacked approach and finds no gap; step 42's
      tests pass unchanged.
- [x] Quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 42's entrance gap fix ([step 42](../../S-42-entrance-gap/tasks.md)).

## Result
✔ `173e312` · quick ✔ 3587 passed; gate and full: lead batch · unbacked sizing not wired into `outdoor_dungeon_spec` (follow-up)
