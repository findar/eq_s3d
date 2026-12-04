# 1 — Rails and open wells

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-178-Req-1](../requirements.md#s-178-req-1). Read `styles/dungeon.json` `stair_wells`; let a Switchback or stair tower draw its well walled (with the divider's thickness kept), railed (a low divider of about 4-4.5 u over the upper lane) or open (lanes abutting) at about stock's share, from the zone's seed; check the gate catches a fall from the upper lane to the lower where the well is open.

## Done when
- [x] A sweep of the stair builds (step 140's set): the share walled, railed and open after; every build passes the gate; a test per kind; goldens recaptured and listed; not checked in 3D noted.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 140 and 177's archives have the divider and the survey.

## Result
✔ b1dcb45d · quick ✔ 4193 passed; gate and full: lead batch; full ✔ 5912 passed (lead batch `b33cb97f`)
