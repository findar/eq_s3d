# 1 — Map the row

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-305-Req-1](../requirements.md#s-305-req-1). Set the zone row's `ztype`, sky, outdoor flag, fog colour and clip planes from the zone type and enclosure as umbrella decision 19 says, reading stock zones' rows of each kind for the values (dungeons indoor with no sky; wilderness outdoor with a sky; an outdoor dungeon outdoor).

## Done when
- [x] The SQL for a dungeon, a cave, a city, a wilderness and an outdoor dungeon: each row's values (a table in the commit, with the stock zone each copies); the SQL loads in the export tests; the export tests in full. A look in the client is the user's (noted in the commit).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 17's archive (decision 5); [docs/GUIDE.md](../../../../../GUIDE.md).

## Result
✔ 69aa34df · quick ✔ 4875 passed; gate and full: lead batch; full ✔ 6695 passed (lead batch `8282fca7`)
