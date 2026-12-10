# Archive — S-404 Hewn raised floor

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Hewn raised floor is step 404** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Stock's hewn raised floor is rising floor, so ours comes from the style's relief, not the dais** (task 1). The survey's raised rooms in the five hewn stock zones are mostly one broad piece along a wall, 0.1-0.49 of the room, climbing gently. Hewn `floor_relief_h` goes to `[0.0, 0.8]` (up to 4.8 u, the top of stock's 4.9 u band); 1.0 measured higher but took the room corpus to 5.0014 MB, over P-9-88's 5.0 MB.

## Follow-ups

- [P-5-308](../../OPEN.md#p-5-308): A hewn dais covers 0.08-0.15 of its room's box (`_dais` shrinks it to fit at the nearest inset, down to 0.35, before it tries a dais further from the wall), so the room survey reads 0.05-0.07 of the room raised and never counts it; stock's daises are about a quarter of the room (`generators/room_layouts.py` `_dais`, shared by every style).
- [P-9-88](../../../P-9-engineering/OPEN.md#p-9-88): The room corpus is 4.99 MB against `test_room_context`'s 5.0 MB: any change that adds floor height to recorded rooms will cross it.
