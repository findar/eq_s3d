# Tasks — S-119 Stock bands (roadmap step 119)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-119-stock-bands/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Re-derive the bands
  - Card: [cards/01-bands.md](cards/01-bands.md)
  - Type: agent · Size: M · Depends: —
  - Owns: tests/test_decor_bands.py (`BANDS`, `HARD_PER_ROOM` and their source notes), rules/decor/catalogue.json (observed fields from `decor_survey.py --write` only), scripts/decor_survey.py (the `--write` path only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
