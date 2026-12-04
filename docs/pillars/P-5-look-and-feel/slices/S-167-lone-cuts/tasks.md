# Tasks — S-167 Lone cuts (roadmap step 167)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-167-lone-cuts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Move, not drop
  - Card: [cards/01-move.md](cards/01-move.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/placement.py (the cut move only), rules/decor/rooms.toml (that altar line only), tests/test_decor_placement.py, a room fixture per case

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
