# Tasks — S-238 Texture record (roadmap step 238)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-238-texture-record/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Record the draw
  - Card: [cards/01-record.md](cards/01-record.md)
  - Type: agent · Size: S · Depends: —
  - Owns: server/app.py (the answer's textures field only), web/src/main.ts (the readout row only), main.py (the CLI's record only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
