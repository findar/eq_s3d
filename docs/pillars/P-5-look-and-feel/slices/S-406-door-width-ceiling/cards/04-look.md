# 4 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 4.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✔ passed 2026-12-23

◐ 2026-12-23, the afternoon look ([results](../../../../../acceptance/RESULTS-2026-12-23-pm.md), [room_2's roof](../../../../../acceptance/results-2026-12-23-pm/406.3-room2-roof.jpg)): 406.3 passed on the roofs [task 6](06-warren-roofs.md) made, so every test of this look has passed or been retired. In the gnoll warren at seed 1 every room's roof rises and falls: 26% to 49% of each roof sits under 0.85 of its peak (room_2 26%, room_8 29%, room_10 29%), with at least one gnoll of headroom at the room edges. The stalactites check, a SHOULD, was not judged: the default Decor hangs none.

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 406.3 failed: in the gnoll warren at seed 1 only room_3's roof rises and falls; room_2's and room_8's lie nearly flat ([P-5-391](../../../OPEN.md#p-5-391)); [task 6](06-warren-roofs.md) fixes it. 406.1's rooms had changed kind; it was re-pointed after the run and still waits.

◐ 2026-12-23, a later look: 406.1 passed (the ogre warren's domes and doorways at seed 1). 406.3 still waits, on the roofs [task 6](06-warren-roofs.md) fixed.

406.2 retired 2026-12-23: proven by `test_door_width_ceiling::test_a_raced_door_is_its_race_width_and_its_mouth_meets_it`; 406.1 and 406.3 still wait (the owner's decision).
