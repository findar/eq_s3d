# Design — S-467 Mesh families

How [phase 5's step 1](../../../../REARCHITECTURE.md#phase-5-split-meshbuilder) fits today's code. Read with [`requirements.md`](requirements.md).

## Where the plan and the code differ

Read from master `a9b2c623`. The cards are written to the code.

| The plan says | The code today | So the cards |
|---|---|---|
| Six families: rooms and walls; corridors and winding; stairs and spirals; pits and wells; bridges and rails; breaches and doors | Three more groups fit none of them: a room's and a corridor's floors (grids, sills, covers, fades, lips: 17 methods, 669 lines), liquids (floods, lava, lavafalls, vents: 9, 338) and a room's feature solids (5, 162) | make nine families, each its own module |
| "Corridors and winding" is a family that moves | `add_corridor` keeps per-corridor values on the builder and clears them after, `_emit_route` orders a passage's parts, and `_add_leg` picks each leg's body. Steps 3 and 4 rework exactly these, and the plan keeps `_emit_route` as the one funnel | move the leg bodies, corners, junctions and the entryway's end wall; leave the funnel and its per-corridor helpers on `MeshBuilder` for steps 3 and 4 |
| Plain functions "that take the builder and a piece of the spec" | Most methods take geometric values (`_stair_piece(along_x, u0, u1, v0, v1, fz, cz, edges, ...)`); a few take a spec piece (`add_room(room, spec)`) | keep every signature as it is, with the builder in front as `mb` |
| [Rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan): 44 private names of `generators.geometry` imported by tests, and six scripts | 19 private module names reached by tests (imported, or read as `geo._x`), and four scripts import the module (`measure_corridors`, `rule_feature_survey`, `stage`, `well_drop_survey`). Tests also call or patch 11 private builder methods | keep every method name on `MeshBuilder` as an alias of its moved function; move a module-level helper only when nothing outside its family uses it, so none needs a re-export |
| Step 2 moves the planners other parts call as a library, naming `_waypoint_zs` and `_leg_ends` | Seven static or class methods are called that way: `_waypoint_zs`, `_leg_ends`, `_bend_square`, `_seam_leg`, `_wall_point`, `_seg_len`, `_door_planes` (by `layout`, `routing`, `transitions`, `sqlexport`, `room_context`, the gate) | leave all seven for step 2, though they sit among corridor and door code |
| "Fewest callers first" | The walk gate (`analyzer/`) calls no family method, only step 2's planners. The callers are geometry's own orchestration, `outdoor_dungeon.py`, `outline_contract.py`, `ladders.py`, `shafts.py`, one survey script and the tests | count callers as below and order the tasks by that count |
| — | Tests patch module names that stair code reads (`well_pick`, `SAFE_FALL`; the survey also `FLIGHT_RISE_H`) and builder methods (`_covers_of`, `_lay_door_sills`, `_add_breach_rim`, `_add_breach_spill`, `add_corridor`) | moved code reads geometry's names when it runs and calls other methods through the builder, so every patch still takes ([module style](#the-module-style)) |
| — | Moved code builds `Polygon` and `Vertex` and reads `FLAG_PASSABLE` from `core.ter`, which the part map lists only for `geometry` | a family module takes them through `generators.geometry`, as its other names, so the known list gets no new line; step 8 replaces them with scene types |
| The phase holds `geometry.py`, `room_layouts.py` and `room_features.py` | This step's code is all in `geometry.py` | edit only `geometry.py` of the three |

## The families

Methods are `MeshBuilder`'s, with their lines in `geometry.py` (body and docstring). A caller is a method of the builder outside the family, a function of `geometry.py`, or a file outside it that calls one of the family's methods: the count orders the tasks. Private helpers are module-level functions and classes of `geometry.py` that only this family's methods use, with no user anywhere else, tests included; they move with it. Constants and public functions stay in `geometry.py` for step 2.

| Task | Family | Module | Methods | Lines | Private helpers that move | Callers |
|---|---|---|---|---|---|---|
| 2 | Pits and wells | `mesh/pits.py` | `_add_pit_ramp`, `_pit_poly`, `_well_walls`, `_well_face` | 4, 330 | `_span_less`, `_shared_spans`, `_rail_split`, `_rail_chains`, `_rail_run` (146 lines) | 1: stairs' `_add_planned_stair` |
| 3 | Bridges and rails | `mesh/bridges.py` | `_add_bridge_leg`, `_add_bridge_span`, `_facing_quad`, `_well_rail`, `_rail_bar`, `_rail_posts`, `_rail_quad` | 7, 181 | none | 2: `_emit_route`; pits' `_well_walls` |
| 4 | Floors, sills and covers | `mesh/floors.py` | `_lay_floor_grid`, `_floor_grids`, `_grid_faces`, `_grid_polys`, `_lay_corridor_grid`, `_lay_door_sills`, `_cut_sill`, `_clip_poly`, `_covers_of`, `_cover_hall`, `_blend_id`, `_fade_faces`, `_refine_fade`, `lip_doors`, `_lay_lips`, `_bare_lips`, `_cover_floor` | 17, 669 | none | 3: rooms' `add_room`; `add_corridor`; `tests/test_covered_floors.py` (calls `lip_doors`, patches `_covers_of` and `_lay_door_sills`) |
| 5 | Liquids | `mesh/liquids.py` | `_add_flood`, `_add_corridor_flood`, `_add_lava`, `_lava_quad`, `_add_lavafall`, `_add_vent`, `_add_flat`, `_add_fan`, `_add_quad_flags` | 9, 338 | `_below_level`, `_flood_material`, `_floor_z_at`, `_poly_area_2d`, `_strictly_inside`, `_weld` (63) | 4: rooms' `add_room`, `_add_room_shell`, `add_outline_room`; `add_corridor` |
| 6 | Feature solids | `mesh/features.py` | `_add_features`, `_add_solid`, `_add_sunken_steps`, `_add_cut_ramp`, `_add_dais_steps` | 5, 162 | none | 6: rooms' `add_room`; liquids' `_add_lava`; openings' `_add_opening`; `tests/test_feature_mesh.py`, `test_gate_features.py`, `test_wall_texel.py` |
| 7 | Stairs and spirals | `mesh/stairs.py` | `_add_planned_stair`, `_stair_flight`, `_stair_piece`, `_stair_wall`, `_stair_riser`, `_tower_lanes`, `_switchback_lanes`, `_add_spiral_stair`, `_vwall`, `_vwall_sloped` | 10, 461 | `_run_u` (5) | 7: `_emit_route`; corridors' `add_junction`; pits' `_add_pit_ramp`; `well_gaps`; `ladders.py`, `shafts.py`, `scripts/well_drop_survey.py` |
| 8 | Breaches and doors | `mesh/openings.py` | `_corridor_mouths`, `_room_mouths`, `_room_flares`, `_flared_door`, `_close_mouth`, `_wrap_reveals`, `_door_runout`, `_door_at`, `_trim_door_ends`, `_trim_at_door`, `_trim_breach_head`, `_add_opening`, `_add_breach_rim`, `add_breach_break`, `_wall_beside`, `_break_wall`, `_put_tri`, `_add_broken_piece`, `_add_breach_spill`, `add_hidden_wall` | 20, 674 | `_RimStrip`, `_ring_triangles`, `_clip_half`, `_det3`, `_tri_normal`, `_unit`, `_cross`, `_dot` (118) | 9: `add_corridor`, `_leg_mouthed`, `build_mesh`; rooms' `_add_room_shell`, `add_outline_room`; corridors' `_add_straight_leg`, `_add_rough_leg`, `_add_winding_leg`; `tests/test_transition_rules.py` (patches `_add_breach_rim`, `_add_breach_spill`) |
| 9 | Corridor legs and junctions | `mesh/corridors.py` | `_add_straight_leg`, `_add_ramp_corridor`, `_add_stepped_corridor`, `_seg_quad`, `_add_rough_leg`, `_add_winding_leg`, `_add_corner_walls`, `_add_bend_wall`, `_add_corner_fill`, `_junctions`, `_junction_cuts`, `add_junction`, `add_end_wall` | 13, 734 | `_two_anchor_runs` (26) | 10: `add_corridor`, `_emit_route`, `_add_leg`, `build_mesh`; bridges' `_add_bridge_leg`; stairs' `_add_planned_stair`, `_stair_riser`; `outdoor_dungeon.py`; `tests/test_wall_texel.py`, `test_winding_mesh.py` |
| 10 | Rooms and walls | `mesh/rooms.py` | `add_room`, `_add_room_shell`, `_add_room_wall`, `add_outline_room`, `_band_walls`, `_cap_walls`, `_set_walls`, `_surround_doors`, `_drop_slivers`, `_hole_edges`, `_wall_courses`, `_face_uv_fit`, `_wall_covers`, `_on_course` | 14, 1330 | `_ceiling_cells`, `_f32`, `_f32_hundredths`, `_loop_runs`, `_room_cuts`, `_wall_openings` (69) | 13: `build_mesh`; openings' `_wrap_reveals`; `outdoor_dungeon.py`, `outline_contract.py`; 9 test files through `add_room` |

In all: 99 methods, 4,879 lines, and 27 helpers, 427 lines, leave `geometry.py`; about 5,050 lines stay. The breaches and doors module is `openings.py` because `generators/doors.py` (the door rule check) and `generators/door_model.py` already exist.

## What stays on MeshBuilder

23 methods, 677 lines, for the later steps:

| What | Methods | Taken up by |
|---|---|---|
| The builder's own store and primitives, used by every family | `__init__`, `material_id`, `add_quad`, `_add_face`, `_faces_up`, `_edge_cut`, `_close_cuts`, `to_ter` | step 8 (scene types) |
| The corridor funnel and what it keeps per corridor | `add_corridor`, `_emit_route`, `_add_leg`, `_leg_mouthed`, `_seam`, `_shaft_water`, `_bridged_wall`, `_ladder_leg` | steps 3 (the build context) and 4 (passage bodies and modifiers) |
| Planners other parts call as a library | `_waypoint_zs`, `_leg_ends`, `_bend_square`, `_seam_leg`, `_wall_point`, `_seg_len`, `_door_planes` | step 2 (`shapes`) |

The class attribute `_EDGE_SIDE` stays too; stair code reads it as `mb._EDGE_SIDE`. So do the module-level planners and constants (`stair_layout`, `bridge_layout`, `_layout_stair`, `_layout_pit`, `SAFE_FALL` and the rest): step 2 sorts them.

## The module style

As [`generators/ladders.py`](../../../../../generators/ladders.py) and [`generators/shafts.py`](../../../../../generators/shafts.py) are written today:

- **A method becomes a module function with the same name** (its leading underscore kept), the builder as its first parameter `mb`. Its body moves unchanged but for the dedent and `self` read as `mb`. A static method becomes a plain function with no builder. Choosing public names is the phase's last re-export commit, which rewrites the callers anyway.
- **A family module imports nothing of ours at its top**: the standard library, and typing names under `TYPE_CHECKING`. Each function imports what it needs from `generators.geometry` (and elsewhere) inside its body, as `shafts._source` does with `from .geometry import _uv_to_xy`. That avoids an import cycle, whichever module loads first, and reads geometry's names at call time, so a test that patches `geo.SAFE_FALL` or `geo.well_pick` still reaches the moved code. `Polygon`, `Vertex` and `FLAG_PASSABLE` come the same way, from `generators.geometry`.
- **Cross-family calls go through the builder**: a moved body keeps calling `mb._add_solid(...)`, not `features._add_solid(mb, ...)`. A test that patches a method on the class (`monkeypatch.setattr(MeshBuilder, "_lay_door_sills", ...)`) still takes.
- **`generators/mesh/__init__.py` holds a docstring only**: it doesn't import its modules.
- A private helper moves with its family to the family module, at its top level, unchanged.

## How geometry.py keeps the names

`geometry.py` imports the nine modules at its top, `from .mesh import pits as _pits` and so on: they import nothing of geometry at load, so the order of loading doesn't matter. Each moved method's `def` is replaced, where it stood in the class, by one line:

```python
    _add_pit_ramp = _pits._add_pit_ramp
    _face_uv_fit = staticmethod(_rooms._face_uv_fit)
```

A plain function set on a class is a method, so every `self._add_pit_ramp(...)` in `geometry.py`, every `mb._add_pit_ramp(...)` in another module, and every test that patches the class attribute works as before, with no call site edited. A static method keeps its kind with `staticmethod(...)`; the family has three (`_face_uv_fit`, `_wall_covers`, `_on_course`, all in rooms). An alias adds no call: the speed guard should not move. The aliases go in phase 5's last re-export commit ([rule 6](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)), with the callers and tests rewritten there.

A moved private helper needs no re-export: nothing outside its family uses it. If a task finds a user the table missed (`grep -rnw <name> --include=*.py .`), the helper stays in `geometry.py` and the task's Result says so.

## The check

Task 1 adds `scripts/check_mesh.py`, which holds the family table above (family, module, method names) and the list of what stays:

- `python scripts/check_mesh.py <family>` exits 0 when none of the family's methods has a `def` in `MeshBuilder`'s body (an AST read of `geometry.py`) and each of its names on `MeshBuilder` is the family module's function (imported and compared). It names any that fail.
- `python scripts/check_mesh.py` with no family lists every method with a body on `MeshBuilder` that is not on the stay list, by family, and exits 0 only when there is none: the step's own "done", and the start of the phase's final AST check.

## Running the tasks side by side

Every family task edits `geometry.py`. Each keeps to its own lines: its methods' `def`s, each replaced in place by its alias line, and its private helpers' definitions, deleted. Task 1 makes everything the tasks would share (the package, the nine stub modules, geometry's import lines, the part map's lines, the check), so a family task touches no shared line, and two family branches merge cleanly unless a hunk of each touches the same line. Methods of two families that stand next to each other (`_well_walls` of pits and `_well_rail` of bridges, at lines 8229 and 8298) keep the blank line between them, so their hunks don't touch.

- **One step branch.** The step lands on master as one merge ([rule 5](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)). The lead makes `agent/s467` from master after tagging `rearch-phase-5-start`; task 1 runs on it; each family task runs in a worktree forked from it (`./scripts/new-worktree.ps1 -Branch agent/s467-<family> -BaseBranch agent/s467`) and the lead merges it back into `agent/s467`, never into master.
- **Three waves**, fewest callers first: tasks 2 to 4, then 5 to 7, then 8 to 10. A wave's tasks run side by side (quick tiers take about 6.7 GB each, so three at once fit); the lead merges them into the step branch in task order, running `python scripts/equiv.py check --fast` after each merge, and the next wave forks from the result.
- **The batch.** When task 10 is in, the lead runs the full corpus, the gate tier and the full tier on the step branch's tip under the heavy lock, then merges it into master and pushes.

## The proof

- `python scripts/equiv.py check --fast` before every `Move:` commit, with no re-record and no warning that the list took over 15% longer than recorded. A difference is a bug in the move. If splitting the move once into smaller `Move:` commits doesn't find it, the task stops and reports ([rule 8](../../../../REARCHITECTURE.md#rules-for-the-whole-plan)); this step has no `Behaviour:` commit.
- `python scripts/check_commits.py` over the task's commits finds none bad (the hook runs it too).
- At the end, the full corpus under the heavy lock (`python scripts/heavy.py run -- python scripts/equiv.py check`), by the lead before the merge and again by the fresh check after it.
- The tests are the proof that names still resolve: every call and patch listed above runs in the quick tier.
