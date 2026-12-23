# Archive — S-404 Hewn raised floor

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A hewn floor rises up to 0.8 H (4.8 u) from the style's relief, as stock's hewn rooms raise a broad part of the floor; the f9 and w11 tests pass again; the tomb golden recaptured | `a73814ff`, `4856500d` |
| 2 | The acceptance section (seed 9) | `edd070b7` |
| 3 | The look (passed 2026-12-23): the raised side climbs gently and lies flat at the doors | — |

Committed on master (5 commits). Batch over `fde1f553`: gate 855 passed; full 7576 passed. The lead's batch over `d69a8b60` holds it: gate 887 passed; full 8289 passed, 5 failed, all 5 pass alone.

## Decisions

1. **Hewn raised floor is step 404**. Opened from open items whose files no step in flight owns.
2. **Stock's hewn raised floor is rising floor, so ours comes from the style's relief, not the dais** (task 1). The survey's raised rooms in the five hewn stock zones are mostly one broad piece along a wall, 0.1-0.49 of the room, climbing gently. Hewn `floor_relief_h` goes to `[0.0, 0.8]` (up to 4.8 u, the top of stock's 4.9 u band); 1.0 measured higher but took the room corpus to 5.0014 MB, over P-9-88's 5.0 MB.

## Follow-ups

- [P-5-308](../../OPEN.md#p-5-308): A hewn dais covers 0.08-0.15 of its room's box (`_dais` shrinks it to fit at the nearest inset, down to 0.35, before it tries a dais further from the wall), so the room survey reads 0.05-0.07 of the room raised and never counts it; stock's daises are about a quarter of the room (`generators/room_layouts.py` `_dais`, shared by every style).
- [P-9-88](../../../P-9-engineering/OPEN.md#p-9-88): The room corpus is 4.99 MB against `test_room_context`'s 5.0 MB: any change that adds floor height to recorded rooms will cross it. Since fixed by step 405 (the corpus 4.99 to 2.80 MB).
