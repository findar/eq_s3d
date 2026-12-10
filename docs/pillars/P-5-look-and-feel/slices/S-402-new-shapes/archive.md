# Archive — S-402 New shapes

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **New shapes is step 402** (stage D of P-5-274, after step 400 made shapes data only). Split in two on the user's question, 2026-12-10, "like if one end is larger than the other": task 1 makes part numbers bands drawn per room, task 2 writes the shapes with them.
2. **A room draws its bands from a stream of its own** (task 1, `outline.draw_outline`): `random.Random` seeded from the room rng's state, read without advancing it, rather than draws appended to the rng after today's. The bands are needed before the Cells are ordered, so they can't come last; reading the state keeps every other draw the room makes, so a banded template moves nothing else and a template without bands takes no new path. A capsule's ends written alike along an axis draw that number once.
3. **`min_width_h` is read on the smallest Box** (task 1, the loader): each part, at every end of its bands, cut to the Box, is at least its `min_width_h` across on a Box 8 H a side (`SIDE_MIN_H`, `semantics.ROOM_SIDE_LIMIT`'s low end), where a Box unit is 4 H. So every part spans at least half the Box each way (a part at the side reaches past the middle), which bounds how deep a dog bone's neck or a clover's notches can cut.
4. **The three shapes** (task 2, `rules/shapes/templates.toml`): the dog bone is two diamond ends (so the waist is a V the floor reaches only through the neck) and a capsule neck; the T a bar capsule and a stem capsule; the clover three ellipse lobes with no middle part. Every part reaches the Box's side at every end of its bands or stops at least 0.2 of a Box unit short (a wall a sliver in from a side is a lip by a door), every neck and stem is at least radius 0.55 (4.4 H on the smallest Box: at exactly 4 H the `narrow` disc cannot pass, seen at a 168 u deep dragon hall), and the hewn floor stays at least 0.69 of the Box (the `fill` rule's 0.65). Weights: halls `bone = 1` beside today's doubled (`long = 6, blob = 2`); hubs and lairs `tee = 1, clover = 1` beside today's doubled; built gets a `lair` row (its `default` doubled, plus the two), so today's shapes keep their proportions.
5. **Task 2 widened its Owns to `tests/test_shape_templates.py`**: the step 398 and 400 tests named their temporary T `tee`, which now clashes with the rule file's (a second file giving a name is refused); renamed `sixth`, and today's-five assertions read `TODAY`.

## Follow-ups

1. **A hewn dog bone or clover can leave a lip by a door** (task 2, stopped there): `_facet_parts`' door rules miss two cases the 2000-draw sweeps found, outside `generators/outline.py`'s band draw and so outside task 2's Owns. (a) A gap in a side between a part's wall and a door's way just over `PASS_MIN` long stays wall, a notch beside the door (bone, sweep draw 127: E door, 6.3 u notch 2.2 u deep). (b) A round part's octagon leaving the side under 45 degrees next to a facet corner cut is not held to 45 by `_steep_by_doors` (clover, draw 706: 3.6 u past an S door). Bone 1, clover 4 of 2000 hewn draws; the T 0.
