# Tasks — S-425 Locks leave geometry alone (roadmap step 425)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-425-lock-geometry/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Find and fix the leak
  - Card: [cards/01-leak.md](cards/01-leak.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the code the leak runs through (first find it: likely `ai/` or `generators/` gating feeding the RNG or the room graph before geometry), `generators/routing.py`, `generators/shafts.py`, `tests/test_properties_build.py` (an `@example` for seed 1835 only)

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
