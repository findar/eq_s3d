# 2 — A build to a scene and back to its archive

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-463-Req-2](../requirements.md#s-463-req-2). `to_scene` converts what `ZoneBuilder.build` holds just before packing; `exporters/eq` turns the scene into archive entries. Nothing calls them in a build yet. `scripts/scene_check.py` builds the corpus's cases and compares the scene's entries with the archive's.

## Done when
- [x] `python scripts/heavy.py run -- python scripts/scene_check.py`: every entry of every full-list case is equal, through a save and a load of the scene.
- [x] It fails, naming the case and the entry, when one hint is dropped from the converter (a test on a small zone).
- [x] `python -m pytest tests/test_scene_eq.py`: pixels to DDS and back is exact, with and without alpha.
- [x] `python scripts/equiv.py check --fast` passes with no re-record.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Read [design](../design.md#what-the-archive-needs-back) first: it lists what loses a byte.
- The partial rebuild reuses its parent's DDS bytes; its case must pass too.
- `to_scene` must not change what it reads: the stages after it use the same `TerFile`.
- An `.eqg` also holds its write time ([LESSONS](../../../../../LESSONS.md)): compare entries, then the archive less its last four bytes.

## Result
✔ 63eb3fa4 · 57 of 57 cases equal · quick ✔ 6186 passed; gate and full: lead batch
