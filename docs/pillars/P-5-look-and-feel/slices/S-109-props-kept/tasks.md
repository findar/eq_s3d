# Tasks — S-109 Props kept (roadmap step 109)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-109-props-kept/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Pause the warm
  - Card: [cards/01-warm.md](cards/01-warm.md)
  - Type: agent · Size: S · Depends: —
  - Owns: server/app.py (the warm only), its tests

- [x] 2. Move, then drop
  - Card: [cards/02-move.md](cards/02-move.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/builder.py (the floor-cut drop only), generators/decor/placement.py (a retry spot), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-109-props-kept.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
