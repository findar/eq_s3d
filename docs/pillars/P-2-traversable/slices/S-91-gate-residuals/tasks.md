# Tasks — S-91 Gate residuals (roadmap step 91)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-91-gate-residuals/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The named seeds
  - Card: [cards/01-seeds.md](cards/01-seeds.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the generator module each seed's cause lives in (name it in the commit; not `analyzer/traverse.py`), their tests

- [x] 2. Retire the drop seam gap
  - Card: [cards/02-gap.md](cards/02-gap.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (`_drop_seams_clear` only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
