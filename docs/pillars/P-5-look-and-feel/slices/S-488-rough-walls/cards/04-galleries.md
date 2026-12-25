# 4 — A gallery's short sections and cut bends

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-488-Req-7](../requirements.md#s-488-req-7) ([`design.md`](../design.md#galleries)): what is left of [P-7-202](../../../../P-7-engaging/OPEN.md#p-7-202), on walls that stand upright. `ROUGH_SPACING` goes from 16 to 8 u, and the outer corner of a bend comes in two thirds of the way to the line between the wall's points either side, so three points share the turn ([decision 12](../archive.md#decisions)). The inner corner stays where it is.

**Held files:** [`generators/geometry.py`](../../../../../../generators/geometry.py), the value of `ROUGH_SPACING` only; [`generators/mesh/passage/winding.py`](../../../../../../generators/mesh/passage/winding.py), `_add_winding_leg` and its new helper `_cut_corners`; [`generators/mesh/passage/rough.py`](../../../../../../generators/mesh/passage/rough.py), the one line that reads `ROUGH_SPACING` (allowed by the lead, 2026-12-24). No signature changes, so phase 5 finds the same functions.

Commit kind: `Behaviour:`, one commit for the spacing and one for the bends, each re-recording the corpus.

## Done when
- [x] In the mine of look 459.3 (mine delve, graph, 30 rooms, moderate, seed 4), `corr_2` and `corr_17` have no flat stretch of wall over 12 u and no bend whose outer side turns at one point: a new test in `tests/test_hall_length.py`; `python -m pytest tests/test_hall_length.py -q` passes.
- [x] No point of a cut corner stands outside the uncut strip, and 2 H stay clear through the bend: `python -m pytest tests/test_winding_mesh.py tests/test_rough_corridors.py -q` passes.
- [x] `python -m pytest tests/test_walls_build.py -q` still passes (`tests/test_wall_relief.py` went with task 3), the 25% polygon limit counted from the baseline in the design.
- [x] `python scripts/equiv.py check --fast` is all the same after the re-record; every case that moved is named in the commit.
- [x] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- A section is also where a ramp may rise ([`docs/LESSONS.md`](../../../../../LESSONS.md#geometry--fields), "A ramp must be SUBDIVIDED"). More sections are safe; a missing one is not.
- Each section draws from the corridor's seeded generator, so 8 u changes every later draw in it. That is expected in the corpus; keep it out of the bends' commit.
- Floor and ceiling run on behind the cut corner. Don't cut them.
- **Pins and lists it will move:** the corpus cases with a rough or hewn corridor, warren and mine first; the recorded rooms in [`tests/fixtures/rooms/`](../../../../../../tests/fixtures/rooms); in [`tests/test_hall_length.py`](../../../../../../tests/test_hall_length.py) and [`tests/test_winding_mesh.py`](../../../../../../tests/test_winding_mesh.py) any count of sections. To check: `tests/test_wind_route_mesh.py`, `tests/test_wind_route_readers.py`, `tests/test_winding_readers.py`, `tests/test_transition_mesh.py`. Name any edited one in the integration note.

## Result
✔ 4b84fff1 (8 u pieces), 31bbc2ec (cut corners) · quick ✔ 6208 passed (at 31bbc2ec); corpus 47 of 47 at each commit; gate and full: lead batch. Seen in the browser viewer with the painted pack, not in the RoF2 client

