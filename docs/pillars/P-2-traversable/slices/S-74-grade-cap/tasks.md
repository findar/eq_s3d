# Tasks — S-74 Grade cap (roadmap step 74)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-74-grade-cap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The grade cap
  - Card: [cards/01-grade.md](cards/01-grade.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (elevation only), its tests

- [ ] 2. Conflicts on the path
  - Card: [cards/02-conflicts.md](cards/02-conflicts.md)
  - Type: agent · Size: S · Depends: —
  - Owns: where `corridor_conflicts` lives (name it in the first commit), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
