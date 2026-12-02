# Tasks — S-108 Record bearing (roadmap step 108)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-108-record-bearing/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Record bearing
  - Card: [cards/01-bearing.md](cards/01-bearing.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the layout record writer (`generators/layout.py` `_layout_record`), tests/pbt_helpers.py (`run_for` only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
