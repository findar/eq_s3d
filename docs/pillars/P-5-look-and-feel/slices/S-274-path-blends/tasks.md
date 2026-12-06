# Tasks — S-274 Path blends (roadmap step 274)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-274-path-blends/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Blend paths and edges
  - Card: [cards/01-paths.md](cards/01-paths.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/wilderness/build.py (the blend's layer map only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
