# Archive — S-471 Passage parts

## What landed

## Decisions

- Task 1: `geometry.py` imports the 16 modules in the card's order (route first, end_wall last) as `_part_<module>`; the part map lists them alphabetically after `generators.mesh.openings`. Each module's docstring names the functions its task moves in, with the task number; a move task drops nothing from it, and may trim the task number once its functions are in.
- Task 2: `check_passage.py`'s parts are named by their modules (`straight`, `door_ends`, `end_wall`...). Each row splits the design's "moves in" into `moves` (the `MeshBuilder` members, each of which must still resolve on the class to the module's function) and `helpers` (`_two_anchor_runs`, and `opening`'s `_ring_triangles`, `_det3`, `_clip_half`, `_tri_normal`, `_RimStrip`, `_unit`, `_cross`, `_dot`: module-level, no alias). A `class` counts as a `def`.
- Task 2: the funnel rule also allows the funnel's own three (`_add_leg` calls itself, `add_corridor` calls `_emit_route`) and matches `ladders.build_leg` by the name `build_leg`. Any attribute read on the name `passage` is a field read. "At load" skips an `if TYPE_CHECKING:` block's body; a package module may import relatively only `..context`, and `route.py` also `.<sibling>`.
- Task 2: `check_context.py` finds every funnel function by name (on `MeshBuilder`, else the one top-level `def` under `generators/mesh/`); a name defined in two places there fails. `PASSAGE_FUNCS`'s module column is now only where each was at step 3's close, or `planned`.
- Task 2, the reach count (fast list, 38 cases; cases reaching, then calls): straight flat 35/378, ramped 28/104; rough 27/239 (rough 0 with a mouth 2/8); winding built 20/43; funnel stair fits 28/67 (tower 25/47, straight flights 3/3, spiral 5/5, pit 2/8, water column 4/4); ladder leg 1/1 (dungeon_ladder); Bridge leg 4/4; bend squares 35/419; Seam 17/34, `split_at_seam` 17/84, `seam_route` 2/4; junction cut, split and square 1 (dungeon_junction); mouths splayed 25/220 (raced door 5/67), closed 2/3; door trim 35/432; reveal 17/198; `opening_jambs` 12/22, frame 9/11, breach 6/11, breach break 5/10; hidden wall 1/2 (dungeon_looped); end wall 29/30.
- Task 2, reached by no fast build, so their cards' tests on a fresh builder are their proof: a stepped straight leg (`_add_stepped_corridor`); a winding leg that falls through; a planned stair that doesn't fit (`build_stair`'s False), a dug ramp, a cramped stair, a ladder well (`ladders.build_well`), and a Switchback through the funnel (only `well_gaps`' measuring builder builds one, 1 case).
- Task 5: `add_corridor` keeps the two comments above `close_mouths` and `flared_mouths`' calls; the functions hold only the loop and the dict, each with a docstring. `mouth.py` reads the zone spec's types only under `if TYPE_CHECKING:` (`from ...zone_spec import ...`). The card's geo line numbers ran 17 lines ahead of task 1's import lines (the loop is now geo 1099 to 1107, `_leg_mouthed` 1391); the code was followed.
- Task 3: no fast build reaches `_add_stepped_corridor`; its proof was six stepped `CorridorSpec`s (x and y, up and down, an offset leg, a Z jog) built before and after the move with the same TER bytes, the stepped leg reached six times through a spy on its alias.

## Follow-ups

## Notes
