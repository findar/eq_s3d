# 3 — The build writes through the exporter

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
One interface, `export(scene, spec, out_dir) -> files`. `ZoneBuilder.build` runs its stages, converts once and calls the exporters asked for; the archive comes from `exporters/eq`. The preview keeps its old writer until task 5. A `Move:` commit.

## Done when
- [x] `python scripts/equiv.py check --fast` passes with no re-record; so does the full list under `scripts/heavy.py run`.
- [x] The build result carries the scene.
- [x] The fast list's time is within 15 % of the recorded one: the conversion is not a second build.
- [x] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- The lights go in to `to_scene`: when `_build_zon` goes, keep how it gathers them (the spec's, the entryway's, the Props', the fills) in the builder, in that order.
- `to_scene`'s `textures` are the zone's own pictures only, the clear rail's and shell's among them; it collects each layer's and each loop's.
- `scripts/scene_check.py` wraps the calls this task replaces. Run it once more just before the switch; after it the corpus proves the same, so delete it and keep the tests that don't need it.
- Three lists of code folders don't know `scene` and `exporters`: `SOURCE_DIRS`, `_CODE_PACKAGES` and `PACKAGES`. Add them in a commit of its own, not the `Move:`.
- Every write still goes through `OutputRoot`.
- The spec values a build writes back stay as they are; phase 7 settles them.
- Keep `EqgZone` importable: two scripts and three tests use it.

## Result
✔ e5daa310 · corpus 38 of 38 and 57 of 57 the same · quick ✔ 6185 passed; gate and full: lead batch
