# 4 — A rock passage is darker than its room

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-502-Req-2](../requirements.md#s-502-req-2): every passage dug in natural rock wears its rock's dark copy ([task 3](03-dark-copy.md)) on its walls and roof, so its doorway reads as an opening from anywhere in the room. No triangle moves.

## Done when
- [ ] [`wall_styles._draw_rooms`](../../../../../../generators/wall_styles.py) darkens the passages last, after the walls' matched tiles, and takes the dark names back first, so a zone dressed twice is the same. A passage's part past a seam is dark too. No room, floor, laid passage or classic layout takes a dark name. Tests in `tests/test_dark_insides.py`: `test_rock_passages_are_dark_inside`, `test_a_classic_layout_takes_no_dark_name`, `test_a_second_dressing_changes_nothing`.
- [ ] What belongs to a dark passage is dark with it, each with its test in the same file: a bridge's shaft, all but an end that `BridgeLayout.ends` calls "wall", which stands in the crossed room's own wall (`test_a_bridges_shaft_is_dark_but_over_the_rooms_own_wall`); the broken rock across a breach, whose rim stays light (`test_a_breachs_rock_is_dark_and_its_rim_light`); a hidden panel seen from inside (`test_a_hidden_panel_is_dark_from_inside`), which would otherwise give the secret door away.
- [ ] A dark copy of a forge's rock doesn't glow: `test_lava_glows_and_the_eqg_is_unchanged` in `tests/test_glb_textures.py` passes. [`to_scene._material`](../../../../../../generators/to_scene.py) lights every material whose name holds `_lava`, so `inside_lava_wall` and `inside_lava_ceiling` would shine at full strength on the page. Unless master has it already, it goes by the name's end instead (`liquid_lava` and `wild_lava` are the only lavas). The tried code has that fault.
- [ ] [`transitions._raster_walls`](../../../../../../generators/transitions.py) takes a dark copy for its rock. Only tests read it, and one of them takes a change of light for a seam away from its door without this. It is slow, so the quick tier never shows it: `python -m pytest tests/test_transition_rules.py::test_every_wall_seam_in_a_district_zone_is_on_its_door_line -n 0 -q` passes, its four seeds unchanged.
- [ ] The artist's brief and [`scripts/material_snapshot.py`](../../../../../../scripts/material_snapshot.py) leave dark copies out: `python scripts/material_snapshot.py --check` exits 0, `tests/test_theme_brief.py` passes, both fixtures untouched.
- [ ] Four tests compare names through `plain_rock` and change in nothing else: one each in `tests/test_corridor_materials.py`, `tests/test_covered_floors.py`, `tests/test_transition_rules.py` and `tests/test_texture_conformance.py` (which holds the dark picture to its rock's, pixel by pixel).
- [ ] The corpus (`python scripts/heavy.py run -- python scripts/equiv.py check`): only the 25 cases with a passage dug in rock move, none in its triangles, and they are recorded again in the same `Behaviour:` commit. They are the six `districts_*` but `sequential`, `dungeon_hewn`, `_junction`, `_large`, `_levels`, `_ogre`, `_rough`, `_shaft`, `_warren`, `_winding`, `edit_replay`, `generate_dungeon` (a mine since step 492 task 3), `generate_outdoor`, the three `outdoor_dungeon_*`, `rebuild_decor`, `server_dungeon` and the three `tint_*`. No room recording moves.
- [ ] Eleven pinned hashes move and no other: `classic_eq` and `warren` in `test_topology_levels`, the seven of `BEFORE` in `test_graph_drops`, `rough` and `hewn` in `test_walls_mixed`.
- [ ] The files that read passages run whole, slow cases included, under the lock, and fail nothing that passes on the branch's base: `test_transition_rules`, `test_covered_floors`, `test_transition_mesh`, `test_floor_seams`, `test_gate_transitions`, `test_partial_rebuild`, `test_resize`, `test_bridges`, `test_hidden_walls`, `test_wall_texel`, `test_wall_textures`, `test_walls_build`, `test_room_context`, `test_texture_conformance`, `test_corridor_materials`, `test_junctions`, `test_decor_builds`.
- [ ] The nine places the judges marked are drawn before and after from the branch's own builds and looked at; the commit body says what they show.
- [ ] The quick tier passes under the lock.

## Pitfalls
- Leave the floors alone: natural ground may not cut hard at a door ([`docs/LESSONS.md`](../../../../../../docs/LESSONS.md), "A texture blend respects what the two materials are").
- A bridge with only its roof dark looks worse than today, and a shaft dark all round draws a straight line across the crossed room's flat wall (6 of 13 rock bridges).
- The names taken back first are the passages' alone: `resize.redress` keeps the old transitions to give their look back.
- What works from a passage's wall name after the walls are dressed must take `plain_rock(name)`: a frame cut from its wall ([step 500 task 11](../../S-500-misfits/tasks.md)) and a rail's stone ([step 497 task 11](../../S-497-picked-shapes/tasks.md)) both do.
- Don't call `_drop_unused` after `finish_transitions`.

## Result
