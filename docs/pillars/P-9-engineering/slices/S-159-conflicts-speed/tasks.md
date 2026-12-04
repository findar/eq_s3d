# Tasks — S-159 Conflicts speed (roadmap step 159)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-159-conflicts-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Conflicts
  - Card: [cards/01-conflicts.md](cards/01-conflicts.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`corridor_conflicts` and what only it calls), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
