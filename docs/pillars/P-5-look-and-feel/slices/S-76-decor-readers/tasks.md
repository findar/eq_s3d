# Tasks — S-76 Decor readers (roadmap step 76)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-76-decor-readers/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. decor_stage matches the build
  - Card: [cards/01-stage.md](cards/01-stage.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/stage.py (`decor_stage` only), tests/test_room_tools.py

- [x] 2. Walk-surface readers
  - Card: [cards/02-readers.md](cards/02-readers.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the callers of `analyzer.traverse` walk surfaces in scripts/ and analyzer/ (name them in the first commit), their tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
