# Tasks — S-95 Steady tests (roadmap step 95)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-95-steady-tests/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Load-free timing
  - Card: [cards/01-timing.md](cards/01-timing.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_wilderness_trees.py, tests/test_bridges.py (the bridge count only)

- [x] 2. Thorough failures
  - Card: [cards/02-thorough.md](cards/02-thorough.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the module each failure's cause lives in (name it), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
