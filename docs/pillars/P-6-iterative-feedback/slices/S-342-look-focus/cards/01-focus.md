# 1 — Focus links

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-342-Req-1](../requirements.md#s-342-req-1). A `focus=` address key (a room id, a corridor id, a region id such as `lava_6`, or `x,y,z`): once the build loads, frame that object (its bounds from the sidecar), hide every other room's mesh, the labels but its own and the wireframes; a "Show neighbours" toggle brings back the rooms joined to it. An unknown id leaves the view as it is with a note. Add `focus=` to the acceptance link format.

## Done when
- [x] Web tests for the address key and the framing; the frontend builds; a focus link for seed 2002 room_2 and for lava_forge seed 2 `lava_6` checked with the built-in browser on the lead's port 5180 (screenshots in the commit body); the address and scene tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Never use ports 8000 or 5173 (the user's); the lead's servers are 8010 and 5180.

## Result
✔ e1ca57a1 · quick ✔ 5078 passed; gate ✔ 815 passed; full ✔ 7312 passed + 11 re-run alone (lead batch `df5af516`)
