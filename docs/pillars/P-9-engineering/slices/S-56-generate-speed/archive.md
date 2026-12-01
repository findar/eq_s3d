# Archive — S-56 Generate speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Generate speed is step 56** (the user, 2026-11-30: "Ok continue doing work"). Opened from open items whose files no step in flight owns.
2. **The Prop verdict is kept per walk surface** (task 2): `footprints.check_room_props` keeps its last few verdicts,
   keyed on the floor and spec by identity and on the models in the room graph (names, origins, turns, triangles) by
   value, so the gate pipeline is unchanged and an outdoor dungeon's gate reuses the cut check's verdict.
3. **Task 1 is blocked on its Owns** (task 1): with decor off, `_write_map_artifacts` is 90 to 96% `mapgeom.extract_outline`
   (`generators/mapgeom.py`, not in the task's Owns), plus a second walk surface for a wilderness, whose bowl report
   doesn't hand on the one it built (`generators/wilderness/build.py`). Only the `eqmap.py` readers moved to columns.

## Follow-ups

- Task 1 needs `generators/mapgeom.py` in its Owns (and `generators/wilderness/build.py`, or `analyzer/traverse.py`, to
  hand the bowl's walk surface to the map writer). Decor-off map time, one profiled run each at `cd73a85`: 12-room dungeon 0.65 s
  (12% of generate), 30-room 1.98 s (19%), 12-room outdoor dungeon 1.47 s (19%), wilderness 14.6 s (54%); the
  wilderness's is `_stack_intervals` 6.3 s, `_points_in_tris` 3.2 s, `build_walk_surface` 2.9 s, `_merge_collinear_pieces`
  2.7 s.
- `core/pfs.py` `_read_entry` slices `raw_data[entry.offset:]` per entry, copying the rest of the archive each time:
  reading a 20 MB stock `.eqg` took 18 s and once raised `MemoryError` while another agent's full suite ran.
