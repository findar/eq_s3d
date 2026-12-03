# Tasks — S-137 Hand-count down (roadmap step 137)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-137-handcount-down/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Hand-count down
  - Card: [cards/01-down.md](cards/01-down.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/geometry.py (the hand-count stair's lid only), analyzer/traverse.py (`classify_corridor` and `check_connector`'s stair headroom only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
