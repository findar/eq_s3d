# Archive — S-56 Generate speed

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The map writer reuses the wilderness bowl's walk surface and the outline tracer's hot spots are whole-array: map files byte-identical, decor-off map writing 8.23 s to 2.88 s over four builds (wilderness 6.57 s to 1.82 s, 52% to 23% of generate) | `1eee117`, `55786d8` |
| 2 | Every TER reader reads `TerFile.column`; `check_room_props` keeps its verdict per walk surface, so an outdoor dungeon's gate reuses the cut check's: 38 decor builds identical, outdoor dungeons 33.9 s to 26.1 s (no-cut base 26.3 s) | `3eef71b`, `afeeee9` |

## Decisions

1. **Generate speed is step 56** (the user, 2026-11-30: "Ok continue doing work"). Opened from open items whose files no step in flight owns.
2. **The Prop verdict is kept per walk surface** (task 2): `footprints.check_room_props` keeps its last few verdicts,
   keyed on the floor and spec by identity and on the models in the room graph (names, origins, turns, triangles) by
   value, so the gate pipeline is unchanged and an outdoor dungeon's gate reuses the cut check's verdict.
3. **Task 1's Owns were widened by the lead** (2026-11-30): `generators/mapgeom.py` (speed only, outlines byte-identical)
   and `generators/wilderness/build.py` (only to hand the bowl report's walk surface to the map writer). The bowl report
   now carries `check_bowl`'s walk surface, and the outline tracer's hot spots keep every value and order they had.

## Follow-ups

- `core/pfs.py` `_read_entry` slices `raw_data[entry.offset:]` per entry, copying the rest of the archive each time:
  reading a 20 MB stock `.eqg` took 18 s and once raised `MemoryError` while another agent's full suite ran.
- `tests/test_versions.py::test_versions_lists_every_version` depends on test order: when
  `test_rebuild_is_the_next_version_and_equals_a_generate[change1]` (a `rooms_seed` rebuild, `how` "full") made v2 on
  the same xdist worker first, it fails its `how == "partial"` check. Fails the same way on master `cd73a85`; passes alone.
