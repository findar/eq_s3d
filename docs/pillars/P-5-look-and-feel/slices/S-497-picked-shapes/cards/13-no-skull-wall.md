# 13 — The wall of skulls goes

Index entry: [`tasks.md`](../tasks.md) task 13.

## Goal
[S-497-Req-3](../requirements.md#s-497-req-3): no room is lined with `craft_skull_wall`, and nothing that only served it stays behind.

## Done when
- [x] `[looks.skull_wall]` is out of [`rules/materials/materials.toml`](../../../../../../rules/materials/materials.toml), and `[roles.bone_wall]` picks among the three that stay. Its comment says three ways, not four.
- [x] What only that wall used goes: its set in `styles/texture_recipes.json`; the `skulls` layout of the `bones` painter (`_skull_wall_wall`, `_skull_wall`, `SKULL_WALL`) in `generators/textures/painters/crafted.py`; its part of `generators/textures/structure.py`; `ossuary.skull_wall` in `styles/texture_sheet.json` with its words in `about`; its painted picture with its lines in `pack.toml`, `ledger.json` and `SOURCE.md` under `packs/painted_all/`; its two gallery pictures, by `python scripts/texture_gallery.py`.
- [x] **What it shares stays**: `_set_skull` and `_skull_row` (the other bone walls), and the carved band under the ceiling, whose material is `craft_trim_skulls` and whose profile is also called `skulls`. A search for `skull` afterwards, in the commit body, names what is left and why.
- [x] A saved zone that still names `craft_skull_wall_wall` rebuilds: say in the commit body what it draws (a test exists for a material nobody knows, or add one).
- [x] The tests that name the wall name the three instead (`tests/test_matched_walls.py`, `test_tag_materials.py`, `test_texture_structure.py`, `test_crafted_painters.py`, `test_texture_sheet.py`). No check is loosened: one that only the wall of skulls could fail goes with it, named in the commit body.
- [x] A test: over the tomb's ossuaries of the sweep the suite already draws, no wall is `craft_skull_wall_wall`. It fails on master.
- [x] The tomb at seed 3 (graph, medium, 12 rooms, pack painted_all), `room_2`'s corner, before and after from the same place, looked at, and described in the commit body.
- [x] One `Behaviour:` commit, the corpus and pins re-recorded; only cases with an ossuary move.

## Pitfalls
- The choice is made from a seed over the list's length, so an ossuary that never had the wall of skulls may change its bones too. That is expected; say how many cases.
- `tests/fixtures/material_snapshot.json` and `tests/fixtures/brief/tomb/` are recorded: their own scripts or tests say how.
- The art pipeline paints from the brief ([`scripts/texture_brief.py`](../../../../../../scripts/texture_brief.py)): after this it must not ask for the wall.

## Result

✔ dfbe4a94 · quick ✔ 6495 passed (6491 in the run, four pins re-recorded and run again); gate and full: lead batch
