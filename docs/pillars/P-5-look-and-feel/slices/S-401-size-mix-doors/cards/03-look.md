# 3 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 3.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✔ passed 2026-12-23

The look passes as it stands. The second hall, room_4, is only about 1.24 times the next rooms; that gap is kept as a parked item, [P-5-406](../../../OPEN.md#p-5-406).

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 401.1 failed: in the ogre warren at seed 1 the great hall stands out, but the rooms under it are all about one size; [task 5](05-warren-size-mix.md) fixes it. 401.2 retired 2026-12-23: proven by `test_size_mix_doors::test_raced_doors_leave_the_middle_within_the_corner_margin` (the owner's decision).

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md), [from above](../../../../../acceptance/results-2026-12-23-pm/401.1-top.jpg)): 401.1 on master `262913a`, with task 5 in. In the ogre warren at seed 1 the great hall room_10 stands out (38,111 u², 1.6 times the next room), the smallest rooms are about 4,850 u², the lowest roof is 23 u and the walk check passes. The second hall, room_4 (23,953 u²), is only a quarter bigger than room_7 (19,354 u²) and room_2 (18,716 u²) and reads about room_7's size from above. The run's notes marked that as a fail; the look was then settled as a pass, with the gap parked as [P-5-406](../../../OPEN.md#p-5-406) and [task 6](06-second-hall.md) dropped.
