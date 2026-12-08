# Tasks — S-345 Tree feet and banks (roadmap step 345)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-345-tree-feet-banks/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Tree feet and banks
  - Card: [cards/01-feet.md](cards/01-feet.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/vegetation/placement.py (what a tree marks on the ground), generators/wilderness/build.py (the ground blend near trees only), generators/wilderness/synth.py (`_clamp_rivers_below_banks` and the bank profile), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-345-tree-feet-banks.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
