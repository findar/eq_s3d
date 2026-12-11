# 1 — Grow the hall where the rule found no room

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-415-Req-1](../requirements.md#s-415-req-1). Find the zones whose hall stays short (seeds 1-160, every race's home theme) and why: no match left for the hub rule, `once` spent early, or the graph's budget gone. Make the hub rule apply first or retry on the hall, and keep the hall the biggest room (cap the others below it).

## Done when
- [ ] Halls with 3+ links and halls not the biggest room, per race, master against after, seeds 1-160: at least 19 in 20 with 3+ links and none smaller than another room; link fidelity per race not falling past the noise band (about 0.0035 pooled over 1-160); walk and quality 200/200 on seeds 1-20 and walk at least master on 21-80; quick tier green; goldens and `python scripts/record_rooms.py` / `record_worlds.py --check` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 411's archive (hub rules, `once`, size matches); docs/TOPOLOGY_RULES.md; never loosen a check or swap a seed except as AGENTS.md allows with proof.

## Result

✘ eeeb03a6 c84e064c 35ac577c · quick 5384 passed, 1 failed (`test_edits_outdoor::test_a_digging_races_joined_stair_is_dug`: its case is gone and no seed in 46-400 has it; archive follow-up 2, waiting on a lead ruling); gate and full: lead batch
