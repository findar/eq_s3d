# 5 — The picked shape

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
[S-502-Req-3](../requirements.md#s-502-req-3): a doorway cut bare in rock has no square corner under its roof, and a long level rock passage is no square tube. Both top corners are cut off, the shape the owner picked ([task 2](02-pick.md)): each loses 3 to 5 u by 3 to 5 u in a passage 15 u high, and more in a higher one, each its own size. A level roof edge of 1.6 passage heights or more is cut along its whole length. The floor, the walls and the width at a body's height stay as they are.

## Done when
- [ ] `generators/mesh/passage/corners.py` (new) does it, called once in [`route.add_corridor`](../../../../../../generators/mesh/passage/route.py) after the door ends are trimmed. The tried code is one dense file that holds all five shapes: its rules stay, but it is written again as small named functions with the picked shape alone.
- [ ] `tests/test_passage_corners.py` (new) passes: both corners of every bare rock doorway are cut; the way through keeps its width at 0.4 and 0.6 of its height, and its height over the middle; the judged warren's 118 u run-up (seed 1718275279, `corr_2`) is cut along both roof edges; frames, breaches, laid walls and classic layouts are left; no piece shows its picture at under 0.6 or over 1.6 times its size; a corner follows a winding roof's folds (two caves, each with a slit when cut straight across); a corner with no roof edge behind it is left.
- [ ] `test_a_corridor_wall_and_ceiling_end_at_the_wall_plane` in [`tests/test_floor_joins.py`](../../../../../../tests/test_floor_joins.py) keeps its ten seeds; its two last assertions become one: on a jamb, or on the door's top.
- [ ] The module is named in `scripts/parts.toml` and [`scripts/check_passage.py`](../../../../../../scripts/check_passage.py), and both checks pass.
- [ ] The same dungeons before and after, under the lock: the walk passes in each, no gap, no place that sees out and no crack more, and at most 1.5% more triangles in all (0.8% over 47 when it was tried).
- [ ] The corpus: the same 24 cases as [task 4](04-dark-inside.md) and no other. The room recordings (`python scripts/record_rooms.py --check`): at most these 11, each only in its walls: `cave_graph`, `corrupted_sanctum_sarnak`, `ice_keep_dragon_hewn`, `lava_forge_giant_built`, `mine_delve_ogre_rough`, `outdoor_cave`, `outdoor_tomb_goblin`, `sunken_ruin_lizardman`, `temple_human_hewn`, `tomb_froglok`, `warren_kobold_rough`. The pins of `test_walls_mixed`, `test_topology_levels`, `test_graph_drops` and `test_material_names` that hold a dug passage. All recorded again in one `Behaviour:` commit.
- [ ] The nine marked places are drawn again and looked at.
- [ ] These pass whole, one process each: `test_closed.py`, `test_winding_mesh.py`, `test_wind_route_mesh.py`, `test_rough_corridors.py` (stairs and bridges keep a roughness of 0), `test_drops.py`. Then the quick tier under the lock.

## Pitfalls
- Read the corner's points from the faces just laid. Where no face of the passage stands at the corner, cut nothing: cutting there opened four cracks in a giant's cave.
- Cut a long edge only where it is level and a facing edge stands one passage width away. Cuts along a flight of steps could be seen through.
- Lay each short piece's picture in the piece's own plane. Laid by its length, 18 of them showed it up to ten times stretched.
- Sizes grow with the passage's height over 15: a giant's passage is 55 u high.
- Leave the doorway a breach breaks: corner pieces there turned into about a hundred extra faces.
- Call it only from `add_corridor`: `well_gaps` builds a trial stair without a passage.

## Result
