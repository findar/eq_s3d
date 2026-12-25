# 3 — Natural walls lean in

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-488-Req-1](../requirements.md#s-488-req-1) to [S-488-Req-5](../requirements.md#s-488-req-5) and [S-488-Req-8](../requirements.md#s-488-req-8): the pass in [`design.md`](../design.md#the-pass), in a new module `generators/wall_relief.py`, called once at the end of `build_mesh`.

**Held file:** [`generators/geometry.py`](../../../../../../generators/geometry.py), `build_mesh` only. Its two loops note the polygon range each room and corridor made; one call at the end passes them on. No method, no context field, no other edit in a held file.

Commit kind: `Behaviour:`, with the corpus re-recorded and each moved case named with its reason.

## Done when
- [ ] Lean in only: over a rough, a hewn and a mine zone, every moved point is on the inner side of each plane it started on: `python -m pytest tests/test_wall_relief.py -q -k lean_in`.
- [ ] Sealed: the set of edges with a face on one side only is the same before and after the pass, and no point used by a face that isn't a natural wall moved: `python -m pytest tests/test_wall_relief.py -q -k sealed`.
- [ ] Only natural walls: a zone of built walls, and a hewn room of dressed stone, come out byte for byte the same: `python -m pytest tests/test_wall_relief.py -q -k natural`.
- [ ] 2 H stay clear across every corridor that had them, a climbing corridor's headroom holds, and the polygon count is within 25%: `python -m pytest tests/test_wall_relief.py -q -k "clear or budget"`.
- [ ] The four zones of the design's table pass the walk gate, the cave at seed 1 among them (`corr_33` and `room_17`): `python -m pytest tests/test_wall_relief.py -q -k gate`.
- [ ] `python -m pytest tests/test_walls_build.py tests/test_wall_texel.py tests/test_wall_uvs.py tests/test_rough_corridors.py tests/test_winding_mesh.py tests/test_transition_rules.py tests/test_transition_mesh.py -q` passes.
- [ ] `python scripts/equiv.py check --fast` is all the same after the re-record, and every case that moved is on the design's [first list](../design.md#which-pinned-builds-change), or explained in the commit.
- [ ] The pass takes at most 2 s on the cave at seed 1, 30 rooms; the time, and the gate's time before and after, are in the commit message.
- [ ] The whole build takes at most a quarter longer on each of the four zones ([decision 8](../archive.md#decisions)), and the commit message counts the rock faces left flat in `built` rooms ([decision 3](../archive.md#decisions)).
- [ ] `python scripts/check_parts.py`, `python scripts/check_context.py` and `python scripts/check_mesh.py` pass.
- [ ] The quick tier passes: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`.

## Pitfalls
- **Climbing corridors.** Try them with `foot_lean` on every facet that leans over the floor. `corr_33` of the cave at seed 1 still failed in the prototype and the cause isn't known. Find it. If it can't be cured in this task, stop and tell the lead ([decision 5](../archive.md#decisions)): leaving them upright leaves part of [S-488-Req-1](../requirements.md#s-488-req-1) undone.
- Weld by distance, never by rounding to a cell ([`design.md`](../design.md#what-the-prototype-found)).
- Never loosen the walk gate, and never re-record to pass a check you can't explain.
- No loop over every point in plain Python ([`docs/LESSONS.md`](../../../../../LESSONS.md#performance), "Performance").
- **From task 2:** the ceiling line stays exactly over the foot line (within 0.002 u), or decor skips the piece. An edge between two natural materials (cave rock to earth) is held too: the design's rule 2 as worded misses it. At an inside corner of 75 degrees or more, a knee can make two faces count as facing apart and `wall_seams` reads the seam short: hold the knee there, or show no seam is lost.
- Measure whether a tall prop standing against a wall touches the part that leans, on the cave at seed 1 and the mine at seed 4, and give the count in the Result.
- Keep-outs: 2 H inside every doorway, every Throat, and the wall behind each ladder's head and foot. The prototype had no ladder keep-out.
- A passing gate is not a look: say in the Result that it was not seen in the 3D view, or that it was ([`docs/LESSONS.md`](../../../../../LESSONS.md#geometry--fields), "Geometry / fields").
- **Pins and lists it will move:**
  - [`tests/fixtures/equiv/`](../../../../../../tests/fixtures/equiv): up to 24 cases, two or three of them outside the fast set.
  - [`tests/test_walls_build.py`](../../../../../../tests/test_walls_build.py): the `plumb` and `edge` bands of `rough` and `hewn`, replaced by bands of our own as [the design](../design.md#the-stock-measure) says; other bands stay. Its time budget may trip.
  - [`tests/fixtures/rooms/`](../../../../../../tests/fixtures/rooms), re-recorded with `python scripts/record_rooms.py`, and [`tests/fixtures/decor_cut_floor_spec.json`](../../../../../../tests/fixtures/decor_cut_floor_spec.json) if its room leans.
  - [`scripts/parts.toml`](../../../../../../scripts/parts.toml): the new module's line.
  - Likely, to check: `tests/test_material_snapshot.py`, `tests/test_eqmap.py`, `tests/test_decor_placement.py`, `tests/test_winding_readers.py`, `tests/test_hall_length.py`, and tests that pin a build's digest (`tests/test_export.py`, `tests/test_walls_mixed.py`, `tests/test_bridges.py`, `tests/test_graph_drops.py`). Name in the integration note each one that needed an edit, for it is outside `Owns`.

## Result
Dropped for now, 2026-12-24, on the owner's decision. Built and tried in the 3D viewer, never merged: walls leaning by up to 11 degrees, then two stronger versions, then rock shoulders coming 2, 4 and 7 u into the room from floor to ceiling. In a big room none read as rock under the textures; in plain grey the 7 u shapes were clear, so it is the picture that hides them. The painted pack makes the flat walls read as rock by itself. Kept as [P-5-409](../../../OPEN.md#p-5-409).
