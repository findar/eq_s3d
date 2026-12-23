# 3 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 3.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✘ failed 2026-12-23: the great hall stands out, but the second hall (room_4, 23,953 u²) is only about 1.24 times the next rooms (room_7 19,354 u², room_2 18,716 u²), so it does not read as a second hall; fix: [task 6](06-second-hall.md)

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 401.1 failed: in the ogre warren at seed 1 the great hall stands out, but the rooms under it are all about one size; [task 5](05-warren-size-mix.md) fixes it. 401.2 retired 2026-12-23: proven by `test_size_mix_doors::test_raced_doors_leave_the_middle_within_the_corner_margin` (the owner's decision).

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md), [from above](../../../../../acceptance/results-2026-12-23-pm/401.1-top.jpg)): 401.1 failed again, on master `262913a` with task 5 in. In the ogre warren at seed 1 the great hall room_10 stands out (38,111 u², 1.6 times the next room), the smallest rooms are about 4,850 u², the lowest roof is 23 u and the walk check passes. But the second hall, room_4, is only a quarter bigger than room_7 and room_2 and reads about room_7's size from above. [Task 6](06-second-hall.md) gives the second hall the lead over the rooms after it that the great hall has over it, and writes 401.1 again; its section has left the look list until then.
