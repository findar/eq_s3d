# Tasks — S-195 Shaft config (roadmap step 195)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-195-shaft-config/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The slow config
  - Card: [cards/01-slow.md](cards/01-slow.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_shafts.py (that config's builds only); report any cause in generators/ as a follow-up

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
