# 1 — One redraw with the cut check

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-59-Req-2](../requirements.md#s-59-req-2). Move the redraw both callers share into `room_view` (it takes the build's
cut drops and a Site's standing Structures), and run the floor-cut check on a reroll so a rerolled room never shows a
Prop a build with that seed would drop. Keep a room viewed as built quick (it reads the saved drops).

## Done when
- [ ] Step 57's `tests/test_room_tools.py` passes unchanged; a test rerolls a room whose draw cuts the floor and
      finds the Prop gone.
- [ ] Room view time as built, before and after, in the commit; quick tier; the full suite alone at close (`scripts/heavy.py run -- ...`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
