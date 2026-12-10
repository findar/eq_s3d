# Archive — S-402 New shapes

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **New shapes is step 402** (stage D of P-5-274, after step 400 made shapes data only). Split in two on the user's question, 2026-12-10, "like if one end is larger than the other": task 1 makes part numbers bands drawn per room, task 2 writes the shapes with them.
2. **A room draws its bands from a stream of its own** (task 1, `outline.draw_outline`): `random.Random` seeded from the room rng's state, read without advancing it, rather than draws appended to the rng after today's. The bands are needed before the Cells are ordered, so they can't come last; reading the state keeps every other draw the room makes, so a banded template moves nothing else and a template without bands takes no new path. A capsule's ends written alike along an axis draw that number once.
3. **`min_width_h` is read on the smallest Box** (task 1, the loader): each part, at every end of its bands, cut to the Box, is at least its `min_width_h` across on a Box 8 H a side (`SIDE_MIN_H`, `semantics.ROOM_SIDE_LIMIT`'s low end), where a Box unit is 4 H. So every part spans at least half the Box each way (a part at the side reaches past the middle), which bounds how deep a dog bone's neck or a clover's notches can cut.

## Follow-ups
