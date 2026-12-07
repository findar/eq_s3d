# 1 — Split village from city

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-312-Req-1](../requirements.md#s-312-req-1). When a prompt names open country (forest, plains, hills...) and a small settlement (village, camp, hamlet), plan a wilderness whose Sites lean to camps; a city word on its own, or a big one (city, town, market), still plans a city.

## Done when
- [x] A table of prompts and their zone types before and after (in the commit and a test); the planner tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 129's archive.

## Result
✔ 7faf416c, babfdafe · quick ✔ 4906 passed; planner-importing files in full 930 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
