# Tasks — S-56 Generate speed (roadmap step 56)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-56-generate-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Map files faster
  - Card: [cards/01-maps.md](cards/01-maps.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/pipeline.py (`_write_map_artifacts` only), generators/mapview.py, generators/eqmap.py and generators/mapgeom.py (speed only; mapgeom widened by the lead, 2026-11-30), generators/wilderness/build.py (only to hand the bowl report's walk surface to the map writer; widened by the lead, 2026-11-30), their tests, a timing test if warranted

- [x] 2. TER readers and the Prop check
  - Card: [cards/02-ter-props.md](cards/02-ter-props.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py, generators/vegetation/placement.py, analyzer/style_builder.py, analyzer/extractor.py, generators/outdoor_dungeon.py (its TER grid read only), their tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
