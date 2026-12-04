# Tasks — S-166 Real cuts (roadmap step 166)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-166-real-cuts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Find real cuts
  - Card: [cards/01-cuts.md](cards/01-cuts.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_decor_placement.py or its own test file, a room fixture if one is found

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
