# Tasks — S-156 Far end (roadmap step 156)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-156-far-end/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Far from the way in
  - Card: [cards/01-far.md](cards/01-far.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/decor/placement.py (`far_end` and its door reading only), tests/test_decor_placement.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
