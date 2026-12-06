# Tasks — S-272 Blend edges (roadmap step 272)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-272-blend-edges/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Manifest mode
  - Card: [cards/01-mode.md](cards/01-mode.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/builder.py (`texture_manifest`'s blend entries only), its tests

- [x] 2. Hard at a wall
  - Card: [cards/02-wall.md](cards/02-wall.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/wilderness/build.py (the blend's quad rule only), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
