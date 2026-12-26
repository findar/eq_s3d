# 1 — No hall stands bare

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-502-Req-1](../requirements.md#s-502-req-1). After a room's recipe is placed, a floor whose widest bare circle still has a radius over 6.5 body heights (39 u for a human) gets pillars: two or four in line in a built or hewn hall, a rock column in a rough one. No code looks at this today.

## What there is
- [`place`](../../../../../../generators/room_layouts.py) stands a recipe's Features; a line rolls out, doesn't fit, or isn't there, and nothing looks at what is left. 33 of the 192 rooms in twelve plans, one a theme, are over the limit.
- A patch that does it was tried on 54 dungeons and is in the worker's brief: 0.06 s a dungeon, 3.1% more triangles, all 54 pass the walk, no new gap.

## Done when
- [x] [`generators/room_layouts.py`](../../../../../../generators/room_layouts.py): `place` takes `break_up=False` and does this last, from a random stream of its own, its pillars at the end of the list. `apply_features` asks for it where the room's drawn Structure is over 0, and writes the count as `bare_pillars` in the room's record. `place`'s docstring says what `break_up` is.
- [x] `tests/test_bare_floors.py`, plans only: in each of the twelve themes no floor's widest bare circle is over 6.5 body heights, measured on the generator's own 2 u grid, unless the room's `dropped` says why; no added pillar stands round the room's lamp; a room drawn at Structure 0 takes none; and with the rule off a plan has the same rooms, passages, lamps and first Features. The first fails for all twelve themes on master, and the commit body says so.
- [x] [`tests/test_door_width_ceiling.py`](../../../../../../tests/test_door_width_ceiling.py), `test_a_warrens_race_roofs_rise_and_fall`: it reads each roof at the room's plain height (`semantics.plain_height`), because the pillars raise the roof and its fall becomes a smaller share.
- [x] [`tests/test_pillar_height.py`](../../../../../../tests/test_pillar_height.py), `test_every_pillared_room_is_taller_than_its_plain_peers`: what it wants is also no higher than the room over it allows (`semantics._above_limit`), and never under `base`.
- [x] [`tests/test_features_sweep.py`](../../../../../../tests/test_features_sweep.py): the bars of 0.60 and 0.66 count the recipes' own solids; all solids together have a bar of 0.75 ([decision 2](../archive.md#decisions)).
- [x] The corpus (`python scripts/heavy.py run -- python scripts/equiv.py check`): a case moves only if one of its rooms has `bare_pillars` in its record, and no city, wilderness or classic case does. Those are recorded again; so are the room recordings (`python scripts/record_rooms.py`) and the pins that moved, in the same `Behaviour:` commit.
- [x] [`docs/TOPOLOGY_RULES.md`](../../../../../../docs/TOPOLOGY_RULES.md), "Room layouts", says what the rule does, and that a room drawn at Structure 0 stays bare. The comment over `[types.passage]` in [`rules/rooms/layouts.toml`](../../../../../../rules/rooms/layouts.toml) says passages and sumps stand bare up to that size.
- [x] Stills before and after, looked at: `lava_forge` seed 1787743069, room_12 (four pillars); `war_city` seed 1337736133, room_2 (four); `cave` seed 761297105, room_2 (two) and room_6 (one). Each built with `python main.py generate --zone-type dungeon --layout graph --rooms 16 --size medium --dungeon-theme <theme> --decor none --seed <seed> --pack painted_all`. The commit body says what you saw, room by room.
- [x] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- A room has one lamp, over its middle. A pillar round it is dark on every side.
- The random stream is copied before anything in `place` draws. Anywhere later, every room's draw moves.
- Count bare floor by the Features' own outlines, not by `grid.taken`: that holds a platform's steps too.
- Measure on the 2 u grid. On a finer one three rooms read 39.1 to 39.9 u, and the test would fail for nothing.
- A set stands whole or not at all; one pillar alone stands only in a rough room, or where no set fits. Never a platform as filler: it marks a zone's few important rooms.
- No second, lower limit for rooms that hold nothing: it was tried, and rests on a single judge's mark.
- Any pillar raises its room's roof (step 436). Where a race's roofs are uneven, change the test, not the roof.
- A new pillar can bring an old hole into view, because the places the check stands at move a little.
- [Step 427](../../S-427-sunken-aisle/tasks.md)'s daises and [P-5-351](../../../OPEN.md#p-5-351) change the same file: one after the other.

## Result
✔ 330772b2 · quick 6514 passed; gate and full: lead batch
