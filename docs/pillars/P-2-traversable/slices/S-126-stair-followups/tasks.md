# Tasks — S-126 Stair follow-ups (roadmap step 126)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-126-stair-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Spirals and mid-size climbs
  - Card: [cards/01-shapes.md](cards/01-shapes.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (the stair layouts only), their tests

- [ ] 2. Headroom both ways
  - Card: [cards/02-lid.md](cards/02-lid.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/geometry.py (the stair lid only), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-126-stair-followups.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
