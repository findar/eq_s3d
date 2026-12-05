# Tasks — S-231 Pit gap (roadmap step 231)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-231-pit-gap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Find and fix
  - Card: [cards/01-fix.md](cards/01-fix.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the module the bisect names (name it in the first commit), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
