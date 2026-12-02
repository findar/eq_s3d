# Tasks — S-101 Tunnel bar (roadmap step 101)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-101-tunnel-bar/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cap the run
  - Card: [cards/01-cap.md](cards/01-cap.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outdoor_dungeon.py (`plan_dungeon`'s bar only), its tests

- [x] 2. Docs
  - Card: [cards/02-docs.md](cards/02-docs.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/record_worlds.py (the comment only), the rule-set docs (name the file)

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
