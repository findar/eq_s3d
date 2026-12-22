# 11 — One passage classifier in `shapes/passages.py`; the Sidecar and the maps read it

Index entry: [`tasks.md`](../tasks.md) task 11.

## Goal
One function names a corridor's worked-out shape: its kind (bridge, stair, ramp, flat), its rise, and its stair's shape, risers, flights and landings. It is made by moving `builder.stair_shape`, `STAIR_SHAPES`, `shafts.shaft_fits` and `connector_record`'s kind lines into `generators/shapes/passages.py`, and the Sidecar's connector record and both maps' stair marks read it ([the classifier](../design.md#the-classifier); [S-468-Req-5](../requirements.md#s-468-req-5), [S-468-Req-2](../requirements.md#s-468-req-2), [S-468-Req-3](../requirements.md#s-468-req-3)). No build changes. Runs in a worktree forked from the step branch after wave 5: `./scripts/new-worktree.ps1 -Branch agent/s468-passages -BaseBranch agent/s468`.

## Done when
- [x] `STAIR_SHAPES`, `stair_shape` and `shaft_fits` are defined in `generators/shapes/passages.py`, their bodies unchanged but for the in-body imports (`stair_layout` from `.stairs`; `shaft_fits` is the module's own); [`generators/builder.py`](../../../../../../generators/builder.py) and [`generators/shafts.py`](../../../../../../generators/shafts.py) import them back where they stood. (`Move:` commit 1.)
- [x] `PassageShape` and `passage_shape(c, rooms)` are defined there as [the design](../design.md#the-classifier) gives them, `passage_shape` holding `connector_record`'s four `kind` lines. `connector_record` builds each record from it, keys in today's order, `rise` rounded there; `eqmap.stair_marks` reads `passage_shape` in place of `stair_shape`, and `stair_layout`, `hidden_ends` and `hidden_line` from `shapes`. (`Move:` commit 2.)
- [x] `python scripts/check_parts.py` is clean, its known list without `generators.eqmap -> generators.geometry` and `generators.eqmap -> generators.builder` (`--write`), and nothing added.
- [x] `python scripts/check_shapes.py passages` exits 0.
- [x] `python -m pytest tests/test_level_sidecar_maps.py tests/test_bridges.py tests/test_shafts.py tests/test_ladders_build.py -q -n 0` passes.
- [x] `python -c "import generators.shapes.passages"`, `python -c "import generators.builder"`, `python -c "import generators.shafts"` and `python -c "import generators.eqmap"` each succeed in a fresh process.
- [x] `Move:` commits only. `python scripts/equiv.py check --fast` passes before each, with no re-record and no warning that it took over 15% longer than recorded: its `generate_dungeon` case writes the map files and every case hashes the sidecar's `connectors`. A difference is a bug: stop and report to the lead; never re-record.
- [x] `python scripts/check_commits.py agent/s468..HEAD` finds no bad commit.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The Sidecar's JSON is hashed as written: a record's keys must come out in the same order (`kind`, `rise`, `stair`, `risers`, `flights`, `landings`, `switchback`, then `over`, `feed`, `ladder` where set).
- `water_feed` stays in `builder.py` (it reads `shafts.feed_of`, the water column's mesh): `connector_record` still calls it.
- Don't switch the gate, `room_context` or the edits to the classifier here: [what reads the label](../design.md#what-reads-the-label) says why each waits.
- `eqmap` is `exporters.eq`: it may import `shapes`, never `generators` or `builder`. Its other imports stay as they are.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): absolute worktree paths for every edit; commit message from a file in your worktree.

## Result
✔ c06c7a5d · 5846 passed; gate and full: lead batch
