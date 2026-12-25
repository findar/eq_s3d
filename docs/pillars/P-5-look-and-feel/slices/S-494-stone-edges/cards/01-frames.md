# 1 — Frames on every laid wall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-494-Req-1](../requirements.md#s-494-req-1), by [the design](../design.md#1-no-frame-on-the-plain-dungeon-brick).

## Done when
- [ ] The frames are asked for after the last step that names a wall, and once. Say in the commit body which step that is, for each layout engine and for an outdoor dungeon.
- [ ] A new test in [`tests/test_tag_materials.py`](../../../../../../tests/test_tag_materials.py): every theme and no theme, planned at seeds 1 to 5 and not built: a room has a frame exactly when `materials.door_frame` gives one for its final wall, or for its `wall_base`. It fails on master; the body says in how many plans, and for which themes. It takes under 30 s alone, or it is marked `slow`.
- [ ] [`tests/test_door_frame_sides.py`](../../../../../../tests/test_door_frame_sides.py) lists every theme that lays a stone frame (`ZONES`; a `slow` test holds the list): add the ones that now do, and run the whole file with `-n 0`.
- [ ] In the twelve random zones, `frames.py` (copy it with `lib.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\faults\`) finds a frame at the war city's 28 and the sanctum's 10 brick-room doorways, from none, and changes no other theme's count.
- [ ] Look at one war city doorway and one with no theme, before and after, from the same place, and say what you saw.
- [ ] The twelve random zones, built with the change by a copy of `build.py` from `F:\Dev Projects\eq_s3d-scratch\evaldraw\`, all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- `_unframe` takes the frame off a wall that became rock: the frames must be there before it runs, or be asked for by the final wall after it. One of the two, not both.
- `apply_tag_materials` gives a room's own tag its wall: it runs before the frames, as now.
- A frame adds triangles at every such door: the corpus cases for no theme change a lot. That is expected.

## Result
