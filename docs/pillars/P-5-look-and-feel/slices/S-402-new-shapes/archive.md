# Archive — S-402 New shapes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Part numbers as bands: Part numbers as bands, drawn per room | `1cc62417` |
| 2 | Dog bone, T and clover as data, weighted by room kind: Dog bone, T and clover as banded templates; Hewn parts rooms hold the lip rule by doors; goldens and rooms recaptured; Recapture the hewn named-style bytes golden | `d2575880`, `28b29b7e`, `5f41d1d3` |
| 3 | Acceptance section: Acceptance section for the new shapes | `a8722268` |
| 4 | The look: dropped 2026-12-21: replaced by open items P-5-370 to P-5-372 and step 433 | — |

## Decisions

1. **New shapes is step 402** (stage D of P-5-274, after step 400 made shapes data only). Split in two on 2026-12-10 so a shape can vary (one end larger than the other): task 1 makes part numbers bands drawn per room, task 2 writes the shapes with them.
2. **A room draws its bands from a stream of its own** (task 1, `outline.draw_outline`): `random.Random` seeded from the room rng's state, read without advancing it, rather than draws appended to the rng after today's. The bands are needed before the Cells are ordered, so they can't come last; reading the state keeps every other draw the room makes, so a banded template moves nothing else and a template without bands takes no new path. A capsule's ends written alike along an axis draw that number once.
3. **`min_width_h` is read on the smallest Box** (task 1, the loader): each part, at every end of its bands, cut to the Box, is at least its `min_width_h` across on a Box 8 H a side (`SIDE_MIN_H`, `semantics.ROOM_SIDE_LIMIT`'s low end), where a Box unit is 4 H. So every part spans at least half the Box each way (a part at the side reaches past the middle), which bounds how deep a dog bone's neck or a clover's notches can cut.
4. **The three shapes** (task 2, `rules/shapes/templates.toml`): the dog bone is two diamond ends (so the waist is a V the floor reaches only through the neck) and a capsule neck; the T a bar capsule and a stem capsule; the clover three ellipse lobes with no middle part. Every part reaches the Box's side at every end of its bands or stops at least 0.2 of a Box unit short (a wall a sliver in from a side is a lip by a door), every neck and stem is at least radius 0.55 (4.4 H on the smallest Box: at exactly 4 H the `narrow` disc cannot pass, seen at a 168 u deep dragon hall), and the hewn floor stays at least 0.69 of the Box (the `fill` rule's 0.65). Weights: halls `bone = 1` beside today's doubled (`long = 6, blob = 2`); hubs and lairs `tee = 1, clover = 1` beside today's doubled; built gets a `lair` row (its `default` doubled, plus the two), so today's shapes keep their proportions.
5. **Task 2 widened its Owns to `tests/test_shape_templates.py`**: the step 398 and 400 tests named their temporary T `tee`, which now clashes with the rule file's (a second file giving a name is refused); renamed `sixth`, and today's-five assertions read `TODAY`.

6. **Task 2's Owns widened to `generators/outline.py` (`_facet_parts` and its door rules) and `docs/TOPOLOGY_RULES.md` (the shape list)**, the lead's call, 2026-12-10, after the hewn sweep found lips the data couldn't hold. Three rules, each only on the parts path (today's five never take it, so record_rooms, record_worlds and the goldens don't move with them): a piece the slit or door passes fill takes the rest of its Cell (a Throat's line had left a 2.2 u strip of wall by a dog bone's door); `_steep_by_doors` reads a wall past a point the Box's side cut just inside it (a clover lobe 0.3 u in, then 40 degrees); and notches are judged in groups of touching pieces, a group within a door's reach no deeper than the lip band being floor at any length (a small clover's 3 u dip between lobes, 13 u from a door).
7. **The new shapes' rough breaches are today's five's families** (task 2): voronoi `lip`, `sliver` and `narrow` at 1 to 6 per 2000 draws, the same rates today's five show in the same sweep, so they are P-5-261, P-5-293 and P-5-292's, not this step's; the card's thorough line reads "no breach family beyond today's five".

## Follow-ups

1. **The new shapes meet today's rough families** ([P-5-298](../../OPEN.md#p-5-298)) (step 402 task 2): 2000 voronoi draws each, bone 6 (sliver 3, lip 3), tee 2 (lip 1, narrow 1), clover 6 (sliver 2, lip 3, narrow 1), against today's five's 1 to 6. They close with [P-5-261](../../OPEN.md#p-5-261) (voronoi lips), [P-5-292](../../OPEN.md#p-5-292) (narrow) and [P-5-293](../../OPEN.md#p-5-293) (sliver).
2. **Hewn rooms raise too little floor** ([P-5-307](../../OPEN.md#p-5-307)), found by the lead's batch over steps 400-403: the f9 hewn tests failed when seed 10's lair drew a clover and its lucky floor bump moved; plain hewn raises floor in about 0.10 of rooms (seeds 2-40), stock 0.15 to 0.65. Step 404.
