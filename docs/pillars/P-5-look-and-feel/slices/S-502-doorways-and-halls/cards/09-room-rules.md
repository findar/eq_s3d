# 9 — Nothing before a door, and something in every big room

Index entry: [`tasks.md`](../tasks.md) task 9. Same branch as [S-500 task 15](../../S-500-misfits/cards/15-floors-pools-rubble.md) and [S-494 task 11](../../S-494-stone-edges/cards/11-round-pillars.md), after both.

## Goal
[S-502-Req-1](../requirements.md#s-502-req-1), [5](../requirements.md#s-502-req-5) and [6](../requirements.md#s-502-req-6). What stands in a room keeps clear of its doorways, rock pillars look like rock, and fewer big rooms are left with nothing in them.

## What there is
All of it is in [`generators/room_layouts.py`](../../../../../../generators/room_layouts.py). The numbers are from 576 rooms: seeds 1 to 3, twelve themes, sixteen rooms each.
- **Doors.** `place` keeps the way from door to door open, but nothing asks what a player sees through a doorway. 16 pillars and blocks stand straight ahead of one and hide a quarter of it or more.
- **Rock pillars.** A pillar's form comes from the finish the room drew, and its picture from the finish it is dressed in, so 50 pillars in rooms of raw rock are square boxes.
- **Bare floor.** [Task 1](01-halls.md) stands pillars where a floor's widest bare circle is over 6.5 body heights (39 u for a human). In [the fault look](../../../../../acceptance/RESULTS-2026-12-26-faults.md) judges marked 24 pictures empty, 15 at once (19 and 12 of them of rooms, the rest of passages), most of them in rooms under that limit: none of the 26 pictures taken in rooms whose widest circle is under 24 u, 10 of 47 from 24 to 30 u, 7 of 29 from 30 to 36 u. And it counts the hole a bridge leaves in a room's roof as something on the floor, so a hall 140 u square stood wholly bare.

## Done when
- [ ] **Doors.** No pillar, block or boulder stands within 4.2 body heights (25 u) straight ahead of a doorway where it covers a quarter of its width or more. `RoomGrid` keeps its doors and answers that for an outline; `place` and `_stand_pillars` ask it. What stands on a platform is let off. A ring of pillars is first turned, in eight steps of an eighth of the gap between two, to where the most of them can stand.
- [ ] **Rock pillars.** In a room whose wall is natural (`recipes.NATURAL`) every pillar takes the rough form, whatever finish the room drew. Blocks, boulders and platforms keep the room's form.
- [ ] **Bare floor.** `_bare_floor` no longer takes the slots. The limit is 5.0 body heights in a built or hewn hall and 4.5 in a rough one, and up to eight stretches are broken up. In a rough room half of what breaks the floor up is a fallen rock instead of a column, up to 3 body heights wide and 1.3 to 1.9 high; the plan's own random stream decides.
- [ ] [`tests/test_bare_floors.py`](../../../../../../tests/test_bare_floors.py) holds the new limits and counts no slot; new tests there, on the same plans: nothing stands ahead of a doorway, and no pillar in a room of natural walls has four square corners. Each fails on master, and the commit body says for how many themes.
- [ ] [`tests/test_features_sweep.py`](../../../../../../tests/test_features_sweep.py): the ceiling on rooms with any solid goes from 0.75 to 0.9 ([decision 7](../archive.md#decisions)); what the recipes place keeps its 0.60 and 0.66, and stock's floor under it still holds.
- [ ] The commit body gives the four numbers over the same 576 rooms. In the trial: solids ahead of a doorway 0; square rock pillars 0; rooms with a solid 0.64 (0.47 on master), the most in one zone 0.88; rooms with nothing in them at all 0.24 (0.37).
- [ ] The walk: all twelve themes at seeds 1 and 2 pass, built with `python main.py generate --zone-type dungeon --layout graph --rooms 16 --size medium --dungeon-theme <theme> --decor none --seed <seed>`. The trial passed 12 of 12 (warren, war city and cave, seeds 1 to 4).
- [ ] [`docs/TOPOLOGY_RULES.md`](../../../../../../docs/TOPOLOGY_RULES.md), "Room layouts", says the three rules.
- [ ] One `Behaviour:` commit a rule, or one for all three if they can't be told apart in the corpus; the corpus, the room recordings (`python scripts/record_rooms.py`) and the pins recorded again, each body saying which cases moved and why. No city, wilderness or classic case moves for the bare floor. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Stills before and after, looked at and described in the commit body: a wizard's lair (seed 211218259, `room_11`), a war city (928760302, `room_6` and `room_9`), a warren (1594440929, `room_13`) and a tomb (1844082772, `room_15`).
- [ ] One quick tier for the branch's three tasks: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Then alone, `-n 0`: `tests/test_properties_build.py`, `tests/test_properties_layout.py`, `tests/test_properties_mapgeom.py`, `tests/test_resize.py`, `tests/test_texture_conformance.py`.

## Pitfalls
- Every new draw comes from the stream task 1 made (`bare_rng`), copied before `place` draws anything. From the room's own stream every later choice in the room would move.
- `test_nothing_else_moves` switches the rule off by setting `BARE_H` to a number. If the limit goes by form, it needs another way to.
- A fallen rock's height goes on top of the platform or slope it stands on, as `place` works out a recipe's boulder (`_local_lift`).
- A tall rock counts as a pillar's stump and raises the room's roof (`semantics.pillar_lift`, `STUMP_SHARE`). That is right.
- A dais's room of its own ([step 427](../../S-427-sunken-aisle/tasks.md)) and [P-5-351](../../../OPEN.md#p-5-351) change the same file: one after the other.
- Tighter limits were tried and rejected: 4.5 everywhere puts a solid in 0.74 of rooms, in all of them in one tomb and one lair.

## Result
