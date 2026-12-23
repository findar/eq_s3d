# 6 — A warren's second hall stands clear

Index entry: [`tasks.md`](../tasks.md) task 6.

## Goal
[S-401-Req-1](../requirements.md#s-401-req-1). The 401.1 look failed a second time on 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md), failure 2; [from above](../../../../../acceptance/results-2026-12-23-pm/401.1-top.jpg)), in the ogre warren at seed 1 on master `262913a`. The great hall stands out: room_10 has 38,111 u² of floor, 1.6 times the next room. The second hall [task 5](05-warren-size-mix.md) drew does not: room_4 has 23,953 u², only 1.24 times room_7 (19,354 u²) and 1.28 times room_2 (18,716 u²), and from above it reads as room_7's size. The rest held: the smallest rooms are about 4,850 u², the lowest roof is 23 u, and the walk check passes.

Why, read at master `f84b49e8` and not run: `embed.crown_hall` keeps every other room's floor to `HALL_LEAD` (0.64) of the great hall's, so the great hall leads the next room by at least 1 / 0.64 = 1.56 times. `embed.second_hall` then draws one room at that cap, and nothing keeps the rooms after it under it: each may stand anywhere up to the same cap. Task 5's test reads the biggest room under the hall against the median under it (2.1 here), which a third and a fourth room close behind the second don't move.

Give the second hall the lead the great hall has. Every room but the two halls has at most `HALL_LEAD` of the second hall's floor, so the second hall is at least 1.56 times the third biggest room, on the floor as built (the Outline's area, as the look read it). At seed 1 the second hall is already at its cap (0.64 of 38,111 is 24,400 u²), so the rooms under it come down: room_7 and room_2 to about 15,300 u² or less. It holds too where a zone already had a room at the cap and `second_hall` drew none. Say in the commit which races' zones change, and what the lead does to the mix measures task 5 reported (biggest over median under the hall, stock Oggok's 2.7) and to each race's edge fidelity (task 5's: no race fell more than 0.008).

Find first where the lead is lost: in the draw (`crown_hall` and `second_hall`), or after it, where a stair's upper room is lifted (`embed.stair_floor`), a dais room is grown, the floor is rounded to whole tiles (`layout.TILE_TOWARD`), or the Outline fills less of one box than another.

Then write 401.1 again in `docs/acceptance/LOOKS.md`, under "Rooms": the section left the list when the look failed.

## Done when
- [ ] A test in `tests/test_size_mix_doors.py`: over seeds 0-19 at the 401.1 link's settings, on built floors (the Outline's area, as `test_an_ogre_warrens_biggest_room_under_its_hall_stands_out` reads them), the second biggest room has at least 1 / `HALL_LEAD` times the third biggest's floor, less only the whole-tile rounding you state. The least and the mean of that ratio over the seeds, before and after, in the commit body. `python -m pytest tests/test_size_mix_doors.py tests/test_topology_embed.py -q` green.
- [ ] The walk gate passes the 401.1 link (the server's generate validated in one attempt).
- [ ] `python scripts/equiv.py check --fast` differs only in raced builds, re-recorded in a `Behaviour:` commit that names them.
- [ ] 401.1 is in `docs/acceptance/LOOKS.md` again with its contents line, naming the seed and rooms as built (the first seed from 1 where both halls stand clear); `python scripts/check_links.py` clean. The integration note names its "Waiting on the user" row.
- [ ] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- Held files ([`AGENTS.md`](../../../../../../AGENTS.md), "The re-architecture"): `generators/semantics.py` (`SIZE_MIX`, `room_bands`, `class_side`) is phase 4d's, and `generators/geometry.py`, `generators/room_layouts.py` and `generators/mesh/` are phase 5's. The lead is a rule of the draw in `generators/topology/embed.py`. If the fix needs a held file, stop and report.
- A size change lays every raced zone out again, so other looks' rooms move (LESSONS, "A layout change moves every open look's rooms"): re-check the raced looks still in the list at their seeds (steps 427 and 426: sarnak seeds 13 and 17, ogre seed 12) and re-point them, or name them in the integration note if their sections are not yours.
- `HALL_LEAD`'s comment says why the hall can't grow instead (the band's top) and why 0.64 (whole-tile rounding): read it before changing either.

## Result
~ dropped 2026-12-23: no longer wanted as a fix. The 401.1 look was settled as a pass the same day, so nothing waits on this task. The size gap it was for is kept as a parked item, [P-5-406](../../../OPEN.md#p-5-406), which holds the measure and the approach above. No code was changed.
