# 4 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 4.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

◐ 2026-12-23 ([results](../../../../../acceptance/RESULTS-2026-12-23.md)): 406.3 failed: in the gnoll warren at seed 1 only room_3's roof rises and falls; room_2's and room_8's lie nearly flat ([P-5-391](../../../OPEN.md#p-5-391)); [task 6](06-warren-roofs.md) fixes it. 406.1's rooms had changed kind; it was re-pointed after the run and still waits.

◐ 2026-12-23, a later look: 406.1 passed (the ogre warren's domes and doorways at seed 1). 406.3 still waits, on the roofs [task 6](06-warren-roofs.md) fixed.

406.2 retired 2026-12-23: proven by `test_door_width_ceiling::test_a_raced_door_is_its_race_width_and_its_mouth_meets_it`; 406.1 and 406.3 still wait (the owner's decision).
