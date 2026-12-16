# 8 — The climax stays deepest through Job B

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal

[S-432-Req-1](../requirements.md#s-432-req-1). Task 1 moves the climax to the farthest room in the graph engine, but Job B (the conflict pass, loops, corridors) rewires and drops links afterwards, so cave (0.68-0.75), classic (0.82-0.85) and Districts (0.77-0.96 per District) fall short of "almost always the deepest" (classic seed 97: a corridor joins the entrance straight to the climax). Re-pick the climax from the farthest rooms after Job B (per District where there are Districts), or keep Job B from shortening the way to it.

## Done when
- [x] The climax is the deepest room (per District) in at least 0.9 of zones for every layout over seeds 1-160, before and after in the commit body, a test over seeds 1-40; walk and quality 200/200 on seeds 1-20 under `scripts/heavy.py`; quick tier green.

## Pitfalls
- [`docs/LESSONS.md`](../../../../../LESSONS.md). Layouts are suggestions: pacing roles never alter geometry.

## Result
✔ 30b6f110 · quick ✔ 5797 passed (1 failure on base too: test_warm_looks); gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch)
