# 2 — Planners

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-89-Req-2](../requirements.md#s-89-req-2). After the LLM's plan, apply the rule planner's topology and rule-set words where the LLM left them empty; check whether step 70's `[races]` table already gives a race with no theme its home theme (P-1-10) and fix what's left.

## Done when
- [x] A test with a stubbed LLM: "a linear crypt" gets the linear set and topology; a test per race with no theme planning its home theme.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ a25252a2 · quick ✔ 4001 passed; gate and full: lead batch
