# 3 — HUMAN: look

Index entry: [`tasks.md`](../tasks.md) task 3.

**Type: human. Agents never tick this.** It waits on the user and blocks only the close; other work goes on meanwhile.

## Result

✘ failed in part 2026-12-11: 413.1 passes, but thin dirt walls stand in room_7; 413.2 can't be judged: every room has thin walls, to be fixed at once; 413.3 passed (seen on master `eca8de67`, after steps 412 and 414). Filed as [P-5-337](../../../OPEN.md#p-5-337).

✔ retired 2026-12-23: 413.2 proven by `test_corridor_clearance::test_raced_clash_moves_a_door_instead_of_dropping_the_link` and the walk gate; 413.1 and 413.3 passed (the owner's decision).

~ dropped 2026-12-23: the owner no longer wants this look. Nothing new is filed for the thin dirt walls: they were [P-5-337](../../../OPEN.md#p-5-337), fixed in step 418.
