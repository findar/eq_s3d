# Tasks — S-268 Ground blend (roadmap step 268)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-268-ground-blend/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Write the blend
  - Card: [cards/01-write.md](cards/01-write.md)
  - Type: agent · Size: M · Depends: —
  - Owns: core/ter.py (version 3's extra floats), generators/wilderness/build.py (the ground materials' blend only), their tests

- [x] 2. Preview the blend
  - Card: [cards/02-preview.md](cards/02-preview.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/export.py or the GLB writer (the blend's second texture and weight only), web/src/scene.ts (the blend shader only), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-268-ground-blend.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
