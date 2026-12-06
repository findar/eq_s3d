# Tasks — S-277 Blend readout (roadmap step 277)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-277-blend-readout/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Show the blend
  - Card: [cards/01-readout.md](cards/01-readout.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/main.ts and web/src/api.ts (the texture readout only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
