# Tasks — S-183 Shaft sweep (roadmap step 183)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-183-shaft-sweep/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The summary
  - Card: [cards/01-sum.md](cards/01-sum.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_shafts.py, tests/conftest.py (its shared builds only)

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
