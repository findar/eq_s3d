# 1 — Decide the dais first; dais rooms large and tall; the stage form

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-426-Req-1](../requirements.md#s-426-req-1), [S-426-Req-2](../requirements.md#s-426-req-2). Move the dais roll ahead of the size and height draw (one seeded stream, so a build stays reproducible), give a dais room the top of its race's size and height bands, and add a `stage` form (a recipe key, say `at = "stage"` or `form = "stage"`) that spans one end of the room wall to wall with its steps along its front. Keep the walk gate and step 407's dais placement rules (doors, headroom) intact.

## Done when
- [x] Over seeds 1-160 (nine races at home theme, 12 rooms, moderate): a dais room's floor area and ceiling height against the zone's median room, before and after, in the commit (after: dais rooms in the top third of their zone by area and height); the share of daises that are stages; fidelity per race within the noise band; walk and quality 200/200 on seeds 1-20, walk 720/720 on 21-80 under `scripts/heavy.py`; `record_rooms --check` clean after re-recording.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The great hall (step 415) stays the biggest room: a dais room may match it, never beat it.

## Result
✔ 7f52333c · quick ✔ 5586 passed; gate and full: lead batch; batch 9c113b03 gate ✔ 855 passed, full ✔ 7816 passed
