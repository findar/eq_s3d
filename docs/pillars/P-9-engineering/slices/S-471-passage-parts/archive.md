# Archive — S-471 Passage parts

## What landed

## Decisions

- Task 1: `geometry.py` imports the 16 modules in the card's order (route first, end_wall last) as `_part_<module>`; the part map lists them alphabetically after `generators.mesh.openings`. Each module's docstring names the functions its task moves in, with the task number; a move task drops nothing from it, and may trim the task number once its functions are in.
- Task 2: `check_passage.py`'s parts are named by their modules (`straight`, `door_ends`, `end_wall`...). Each row splits the design's "moves in" into `moves` (the `MeshBuilder` members, each of which must still resolve on the class to the module's function) and `helpers` (`_two_anchor_runs`, and `opening`'s `_ring_triangles`, `_det3`, `_clip_half`, `_tri_normal`, `_RimStrip`, `_unit`, `_cross`, `_dot`: module-level, no alias). A `class` counts as a `def`.
- Task 2: the funnel rule also allows the funnel's own three (`_add_leg` calls itself, `add_corridor` calls `_emit_route`) and matches `ladders.build_leg` by the name `build_leg`. Any attribute read on the name `passage` is a field read. "At load" skips an `if TYPE_CHECKING:` block's body; a package module may import relatively only `..context`, and `route.py` also `.<sibling>`.
- Task 2: `check_context.py` finds every funnel function by name (on `MeshBuilder`, else the one top-level `def` under `generators/mesh/`); a name defined in two places there fails. `PASSAGE_FUNCS`'s module column is now only where each was at step 3's close, or `planned`.
- Task 2, the reach count (fast list, 38 cases; cases reaching, then calls): straight flat 35/378, ramped 28/104; rough 27/239 (rough 0 with a mouth 2/8); winding built 20/43; funnel stair fits 28/67 (tower 25/47, straight flights 3/3, spiral 5/5, pit 2/8, water column 4/4); ladder leg 1/1 (dungeon_ladder); Bridge leg 4/4; bend squares 35/419; Seam 17/34, `split_at_seam` 17/84, `seam_route` 2/4; junction cut, split and square 1 (dungeon_junction); mouths splayed 25/220 (raced door 5/67), closed 2/3; door trim 35/432; reveal 17/198; `opening_jambs` 12/22, frame 9/11, breach 6/11, breach break 5/10; hidden wall 1/2 (dungeon_looped); end wall 29/30.
- Task 2, reached by no fast build, so their cards' tests on a fresh builder are their proof: a stepped straight leg (`_add_stepped_corridor`); a winding leg that falls through; a planned stair that doesn't fit (`build_stair`'s False), a dug ramp, a cramped stair, a ladder well (`ladders.build_well`), and a Switchback through the funnel (only `well_gaps`' measuring builder builds one, 1 case).
- Task 4: the `_seam` alias sits first in the junction's alias group (after `add_corridor`), and `_seam`'s method went with the blank line below it, so `_bridged_wall` now stands just above `_add_opening`'s alias. `split_at_seam` unpacks `ends` itself and takes `zs[k]`, `zs[k + 1]`, `axes[k]` and the leg's steps as `z0`, `z1`, `along_x`, `steps`, renamed in its moved lines (the slope-share line kept as one line). `seam_route` returns True after its two parts and else `angled and mb._add_winding_leg(...)`; `split_at_junction` returns True after its two `_add_leg`s, False after the loop.
- Task 4: `geometry.py`'s `.routing` import keeps `path_zs`, `split_path` and `strip_corners` (now read only by `seam_route`, inside its body) under `# noqa: F401` on both of its lines; `slope_share` and `slope_z` are `geometry.py`'s own functions, read by `split_at_seam` inside its body. No test or script patches a name the two modules read.

## Follow-ups

## Notes
