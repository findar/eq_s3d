# Tasks — S-54 District purposes (roadmap step 54)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-54-district-purpose/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The condition draw and the District field
  - Card: [cards/01-condition.md](cards/01-condition.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/semantics.py (the condition draw), where `layout.rooms.<id>.district` is written (name it in the first commit; stop and ask if it is generators/layout.py or generators/geometry.py, which step 38 may touch), their tests

- [x] 2. Gate and goldens
  - Card: [cards/02-gate.md](cards/02-gate.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: tests/ (goldens and corpus this slice moves, each named)

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: docs/acceptance/S-54-district-purpose.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3 · Waits on: [P-7-201](../../OPEN.md#p-7-201) (54.1 failed on 2026-12-23; the look comes back with its fix)

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
