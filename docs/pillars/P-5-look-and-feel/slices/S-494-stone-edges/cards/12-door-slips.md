# 12 — Small slips at doors and corners

Index entry: [`tasks.md`](../tasks.md) task 12. Same branch as [step 493's task 7](../../S-493-roofs-match-walls/cards/07-roof-picture.md), last on it.

## Goal
[S-494-Req-7](../requirements.md#s-494-req-7). A stone doorway is one clean frame round its opening, and a rock wall's picture goes round a room without a break.

## What there is
Judges and checkers of [a trial of the four new themes](../../../../../acceptance/RESULTS-2026-12-26-trial.md) found four small faults, in themes old and new:

1. **A plank under a drop's door.** Where a one-way drop comes out high in a wall, `_surround_doors` in [`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py) snaps the frame's foot down to the wall's next bed joint, under the doorway's floor. The strip between the posts then wears one row of the frame's picture drawn out 18 u wide. 11 of 56 dungeons have one.
2. **A splay with no room.** A rough passage's walls slant out to its doorway over 2.5 to 4 u (`room_mouths` in [`generators/geometry.py`](../../../../../../generators/geometry.py)). Where the passage turns right behind the door, only 0.5 u of straight run is left before the turn, so the slant is almost flat on the wall: a dark strip in a rock doorway, and inside a stone frame a strip of bare rock that `_wrap_reveals` takes for wall. 9 of 128 splays in twelve dungeons, 10 in the two sanctums of the trial.
3. **A thin post.** A splay stops 1 u from the wall's end (`MOUTH_CLEAR`), so a frame's post there is cut to a sliver. Of 950 posts in 20 dungeons 108 are under 6 u wide, 51 of them because of a splay.
4. **A break in the rock.** A natural room's wall picture starts at one corner and ends wherever the way round ends, so it breaks there: one or two breaks a room, about 26 a dungeon.

All four were tried together. 36 dungeons, three of each theme, passed the walk check, and in the marked places the doorways read as one frame. The trial's code is named in the worker's brief.

## Done when
- [x] **The plank.** What lies between the posts under the doorway's own floor keeps the wall's picture, for laid frames and for turned ones (iron, timber) alike.
- [x] **The splay.** A passage whose first bend's square starts under 1.5 u past the wall (`MOUTH_RUN`) has no splay at that end, and `_mouth_draws` says so, so the room's wall is cut to the passage's own size. Not only in the passage: then a ring of wall shows inside the frame. A raced door's splay (`door_flare`) stays as it is, since its room's outline was drawn round it before the passage had its route.
- [x] **The post.** In a room whose doors are framed a splay leaves 6 u of wall for the post (`MOUTH_POST`), measured to where the wall really ends (`room_mouths`' `stands`, for a room with an outline) and not to the room's box. It shrinks until that fits, or is none.
- [x] **The rock.** In `add_outline_room` a natural wall's picture (`recipes.NATURAL`) is drawn a little wider or narrower, so that a whole number goes round the room; the wall over a door goes by the same width. A way round under 0.7 of a picture keeps its scale. Laid walls stay exactly as they are.
- [x] A new test file, `tests/test_door_slips.py`, on plans built with `build_mesh` only, one claim a fault, and each fails on master: no doorway frame's picture lies between its posts under the doorway's floor (find a seed with such a drop first and name it); no door of a passage that turns at once has a splay (`corrupted_sanctum` 287458798 has eight such doors); no splayed doorway in a framed room leaves a post under 5 u where the wall without the splay had 6 (`tomb` 2 and `temple` 2); round a cave's and a warren's rooms the picture is unbroken at every corner but where a door or a pillar cuts the wall.
- [x] The walk check passes on the same 36 dungeons (every theme, seeds 1 to 3); the count goes in the commit body.
- [x] Two `Behaviour:` commits: doors (the first three), then the rock. The corpus and pins are recorded again once, with the last commit of the branch.
- [x] Before and after pictures of two sanctum doorways, a drop's door and a warren's doorway, looked at and described in the commit body.

## Pitfalls
- A mouth's draws come from one seed per door. Leave the draws as they are and drop the mouth after them, or every other door's splay changes too.
- `corridor_route` wants the rooms as a dict by id. A passage with a `path` (a winding one) starts with a straight run-out: leave it alone.
- `_wall_over_door` lays the wall over a door: give it the same width, or the picture breaks at every door's top corners.
- The picture's breaks where a passage's wall meets the room's, always at a sharp corner, stay ([P-5-419](../../../OPEN.md#p-5-419)); so do posts cut short because the door itself stands by the wall's end ([P-5-423](../../../OPEN.md#p-5-423)).
- [`tests/test_floor_joins.py`](../../../../../../tests/test_floor_joins.py), [`tests/test_door_width_ceiling.py`](../../../../../../tests/test_door_width_ceiling.py) and [`tests/test_closed.py`](../../../../../../tests/test_closed.py) read the mouths.

## Result
✔ 68c9da08, 4a77d5ac · walk 36 of 36 · recorded 0d4f9185, 5c2f49b5 · quick 6876 passed, 2 pins mended after it and passing alone; gate and full: lead batch
