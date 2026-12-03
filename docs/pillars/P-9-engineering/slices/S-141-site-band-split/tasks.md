# Tasks — S-141 Site band split (roadmap step 141)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-141-site-band-split/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Split the sweep
  - Card: [cards/01-split.md](cards/01-split.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_site_bands.py (that test and its helpers only), tests/conftest.py (ordering only, if needed)

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
