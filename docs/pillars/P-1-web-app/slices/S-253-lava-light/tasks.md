# Tasks — S-253 Lava light (roadmap step 253)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-253-lava-light/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Pool lights
  - Card: [cards/01-light.md](cards/01-light.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/scene.ts (the lava lights only), the sidecar's lava region read, their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
