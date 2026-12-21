# 3 — The build writes through the exporter

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
One interface, `export(scene, spec, out_dir) -> files`. `ZoneBuilder.build` runs its stages, converts once and calls the exporters asked for; the archive comes from `exporters/eq`. The preview keeps its old writer until task 5. A `Move:` commit.

## Done when
- [ ] `python scripts/equiv.py check --fast` passes with no re-record; so does the full list under `scripts/heavy.py run`.
- [ ] The build result carries the scene.
- [ ] The fast list's time is within 15 % of the recorded one: the conversion is not a second build.
- [ ] Quick tier ✔; gate and full: lead batch.

## Pitfalls
- Every write still goes through `OutputRoot`.
- The spec values a build writes back stay as they are; phase 7 settles them.
- Keep `EqgZone` importable: two scripts and three tests use it.

## Result
—
