# Tasks — S-283 Wild vertices (roadmap step 283)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-283-wild-vertices/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Fold unused vertices
  - Card: [cards/01-fold.md](cards/01-fold.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/wilderness/build.py (`build_wilderness_ter`'s vertex table only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
