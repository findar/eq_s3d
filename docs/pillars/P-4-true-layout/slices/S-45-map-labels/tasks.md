# Tasks — S-45 Map labels and layers (roadmap step 45)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-45-map-labels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Plain labels, hulls, layers without an outline
  - Card: [cards/01-map.md](cards/01-map.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py, generators/mapgeom.py (hulls only), tests/test_mapview_layers.py, tests/test_properties_mapview.py, tests/reference_mapview.py; generators/pipeline.py (the render_map_svg call) and tests/test_pipeline.py (the failed-trace test), added by the lead 2026-11-30

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-45-map-labels.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
