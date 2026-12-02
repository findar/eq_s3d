# 1 — Real flights

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-117-Req-1](../requirements.md#s-117-req-1). Measure what generated stairs do now (risers a flight, landings a stair, the shortest flight) over seeds 1-40 of dungeon, temple and fortress at moderate and dramatic; set the flight and landing rule from real-world stairs (a flight of about 10-16 risers climbing up to about 2 body heights, a landing at least as deep as the stair is wide) in the race's H, keeping stock's 2 u risers; no flight shorter than a real one except the stair's only flight.

## Done when
- [x] The before and after table in the commit (risers a flight min/median/max, landings a stair); every build passes the gate; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The user's words are in [P-2-35](../../../OPEN.md#p-2-35).

## Result
✔ 2bd38152, f9ac53fb · quick ✔ 4057 passed; gate and full: lead batch
