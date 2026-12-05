# 1 — Transition survey

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-247-Req-1](../requirements.md#s-247-req-1). Read how stock zones (WLD and EQG, the install read only) change texture between areas: seams on a shared edge, transition textures (a texture that blends two), vertex colour, trim or rubble at the line, a doorway or arch at a theme change, terrain blend layers in EQG; count them by era and zone type; then write design.md: which of them ours would use where (a District's edge, wilderness ground to rock, a room's floor to its corridor).

## Done when
- [x] `python scripts/texture_transition_survey.py` over the install, its counts in the commit; three stock transitions read by hand (named in design.md); design.md with the choice per kind of edge; the survey's test passes.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never write to the install. Step 219's archive has the material names.

## Result

✔ e8194e28 · quick ✔ 4394 passed; gate and full: lead batch; full ✔ 6359 passed (lead batch `92df35ba`)
