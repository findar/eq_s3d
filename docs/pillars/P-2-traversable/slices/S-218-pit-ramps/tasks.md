# Tasks — S-218 Pit ramps (roadmap step 218)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-218-pit-ramps/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Design
  - Card: [cards/01-design.md](cards/01-design.md)
  - Type: agent · Size: S · Depends: —
  - Owns: this slice's design.md only

- [ ] 2. Pit ramp
  - Card: [cards/02-ramp.md](cards/02-ramp.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (a new pit ramp builder only), its tests

- [ ] 3. Pick by race
  - Card: [cards/03-pick.md](cards/03-pick.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the module that chooses a climb's kind (name it in the first commit), its tests

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-218-pit-ramps.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
