# 1 — Band at the entry only

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-314-Req-1](../requirements.md#s-314-req-1). A breach corridor from an intruder's District into a host room takes the intruder's natural floor and walls along its whole length; the host's built floor ends at the host room's entry, where the covered transition sits, and nowhere along the passage. Start from raced seed 2002 (fortress:giant, warren:goblin, intrusion, graph moderate 12), rooms 2 and 7.

## Done when
- [x] Seed 2002 rooms 2-7 and every breach over raced graph moderate 12, seeds 2001-2010: each breach passage's floor material from end to end and where the transition sits (counts before and after, in the commit); the covered and geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 281's archive; [blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate) (a breach is a cause, so a soft edge is right there).

## Result
✔ deddfbb8 · quick ✔ 4940 passed (1 failed on the base too: test_edits_outdoor short joined climb); gate and full ✔ 7166 passed (lead batch `c6a48746`)
