# 7 — A drop's floor ends at the wall

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-489-Req-7](../requirements.md#s-489-req-7). A one-way drop comes out of the wall partway up its lower room. A passage's end stands 2 u inside its room, and at a flush door the floor is cut back to the wall's plane ([step 252](../../../../P-5-look-and-feel/slices/S-252-floor-joins/tasks.md)); a drop's is left, so a strip 2 u deep hangs over the room. It has no underside: a player below who looks up sees out of the level.

## What was tried
In memory, on 2026-12-25: a passage's level floor that stands over the room's floor is cut at the plane as a flush one is. Three dungeons the check refuses are closed by it, and still walk: a temple of 10 rooms, seed 7 (`room_2`, `corr_7`); an ogre's war city, 16 rooms, seed 711 (`room_7`); an ogre's temple, 16 rooms, seed 710 (`room_15`). Four with no drop don't change. The trial: `F:\Dev Projects\eq_s3d-scratch\leadcheck\seed7\try_cut.py`.

## Done when
- [x] A drop's floor ends on the lower room's wall plane, over the whole width of its mouth, a splayed one too. The two docstrings say so; "A drop's ledge keeps its floor" goes.
- [x] A new test in `tests/test_drops.py`: over the zones that file already builds, no floor of a passage lies more than 0.02 u inside the wall of a room whose floor it isn't on. It fails on the old code.
- [x] `test_path_strip_pieces_and_ends` in [`tests/test_wind_route_mesh.py`](../../../../../../tests/test_wind_route_mesh.py) holds a drop's end to the wall plane too (`_at_wall_plane` leaves it 2 u inside today). Nothing else in that file is loosened.
- [x] The three dungeons above are taken by the pipeline at their own seed, and the temple joins `test_a_raced_dungeon_is_closed` in `tests/test_closed.py` (or the test beside it that takes a dungeon with no race). It fails on the old code.
- [x] Twenty more dungeons that have a drop (`CorridorSpec.drop`, about one plan in eight) all walk and are closed; the numbers are in the commit body.
- [x] Seen from the room below, the temple's drop before and after, looked at (`analyzer/still.py`), and described in the commit body.
- [x] `python -m pytest tests/test_drops.py tests/test_graph_drops.py tests/test_wind_route_mesh.py tests/test_closed.py tests/test_winding_mesh.py -q -n 0`.
- [x] One `Behaviour:` commit. The corpus cases that move all have a drop; any other is a bug. `python scripts/check_commits.py` is clean.

## Pitfalls
- `_door_planes` gives the room's floor, and `generators/transitions.py` reads it too. Change what the trim is told, not what the frames are.
- The wall's hole starts at the passage's floor, so the cut edge must lie on the hole's lower edge, or a hairline opens there: `closed_report` counts it as a crack.
- The walk gate reads a drop from where the two floors lie. It took the three above; `tests/test_drops.py` holds the rest.

## Result

✔ 17209a2d · quick ✔ 6495 passed (6491 in the run, four pins re-recorded and run again); gate and full: lead batch
