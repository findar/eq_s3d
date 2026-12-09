# 3 — Pre-built look links

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-342-Req-3](../requirements.md#s-342-req-3). `scripts/warm_looks.py` reads every link in the `OPEN.md` "Waiting on the user" rows' acceptance files, builds each through the server's generate path in the background, and the server answers a link's generate from that build when its inputs match (the same key the build cache uses), so a look link opens without waiting.

## Done when
- [x] Every waiting look link warmed (count and total time in the commit); a warmed link's generate time before and after; the server tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- The warm must give the very build the link would make: same inputs, same seed.

## Result
✔ dbbfd349 · quick ✔ 5078 passed; gate ✔ 815 passed; full ✔ 7312 passed + 11 re-run alone (lead batch `df5af516`)
