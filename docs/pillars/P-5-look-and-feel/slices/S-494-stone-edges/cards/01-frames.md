# 1 — Frames on every laid wall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-494-Req-1](../requirements.md#s-494-req-1), by [the design](../design.md#1-no-frame-on-the-plain-dungeon-brick).

## Done when
- [x] The frames are asked for a second time in `wall_styles._draw_rooms`, right before `_apply_look`, when every wall has its final name. The first call, in `semantics._apply_tag_materials`, stays: it settles the order the materials are added in, and five goldens hold that order.
- [x] A new test in [`tests/test_tag_materials.py`](../../../../../../tests/test_tag_materials.py): every theme and no theme, planned at seeds 1 to 5 with the graph layout and not built: a room has a frame exactly when `materials.door_frame` gives one for its final wall, or for its `wall_base`. It fails on master; the body says in how many plans, and for which themes. It takes under 30 s alone, or it is marked `slow`.
- [x] Three more files hold today's bare doorways and change with this, each with a comment that only the frames moved it: `_boxes` in `tests/test_outdoor_levels.py` also drops `door_surround`; the `classic_eq` golden in `tests/test_topology_levels.py`; the `classic_eq` hash in `tests/test_graph_drops.py`.
- [x] [`tests/test_door_frame_sides.py`](../../../../../../tests/test_door_frame_sides.py) lists every theme that lays a stone frame (`ZONES`; a `slow` test holds the list): add the ones that now do, and run the whole file with `-n 0`.
- [x] In the twelve random zones, `frames.py` by [the measuring kit](../design.md#6-measuring) finds a frame at the war city's 28 and the sanctum's 10 brick-room doorways, from none, and changes no other theme's count.
- [x] Look at one war city doorway and one with no theme, before and after, from the same place, and say what you saw.
- [x] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [x] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A city, and a dungeon with the old `classic` layout, never reach the wall styles (`spec.layout` is None), and have no frames today. They stay as they are: the first release's page builds the graph layout. Say so in the commit body; leave `generators/layout.py` alone, where a call would frame every city door in plaster.
- `_unframe` takes the frame off a wall that became rock: the second call goes before it.
- A frame adds triangles at every such door: the corpus cases for no theme change a lot. That is expected.
- The list of pins above is what a quick try found. More may move in slow tests: each one you change is named in the body.

## Result

✔ 13109b38 · quick: 11 pins moved and recorded, rerun green; gate and full: lead batch
