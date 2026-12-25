# Archive — S-489 Closed rooms

## What landed

## Decisions

1. Opening (2026-12-25): the check comes before the fixes, so the fixes are proved by it. It joins the gate last, and only after a sweep with no false alarm. Cities, wilderness and outdoor dungeons are not judged.
2. Task 1: `analyzer/closed.py` leaves out what is see-through, so on a real build a rail well's `rail_clear` panel hides nothing. An archive read back (`scene_of`) has no surfaces and keeps the panel, as the prototype did. Task 3 has one more post foot to close than design says in the wizard's lair (10) and two more in the tomb (3): the same fault on other storeys, seen through the panel.
3. Task 2: the wall over a low door has a face turned to the passage. `rooms._hole_edges` reads it as a wall beside the hole and narrows the door's frame (tomb seed 6, `room_1`, south). It should skip faces turned out of the room; tried in scratch, the band and closed tests then pass.

## Follow-ups

## Notes
