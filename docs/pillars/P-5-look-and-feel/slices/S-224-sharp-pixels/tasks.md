# Tasks — S-224 Sharp pixels (roadmap step 224)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-224-sharp-pixels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Nearest pixels
  - Card: [cards/01-nearest.md](cards/01-nearest.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the GLB exporter's sampler for `library` materials (name the file in the first commit), web/src/scene.ts (texture filtering only), generators/builder.py (`texture_manifest`'s library entries only), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-224-sharp-pixels.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
