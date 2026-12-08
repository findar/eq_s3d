# Tasks — S-343 Dirt drifts (roadmap step 343)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-343-dirt-drifts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Drifts by cause
  - Card: [cards/01-drifts.md](cards/01-drifts.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/covered.py (drift and spill weights), generators/geometry.py (`_fade_faces` and the floor's blend grid only), their tests

- [x] 2. Lip and fall
  - Card: [cards/02-lip.md](cards/02-lip.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (a tile floor's edge lip and the blend grid), generators/covered.py (the spill's fall curve), analyzer/traverse.py only if the lip needs a step rule, their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-343-dirt-drifts.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
