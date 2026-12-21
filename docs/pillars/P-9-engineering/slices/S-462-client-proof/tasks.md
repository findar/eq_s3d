# Tasks — S-462 Client proof (roadmap step 462)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-462-client-proof/<n>`. A `Type: human` task waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The format gate compares with stock
  - Card: [cards/01-stock-formats.md](cards/01-stock-formats.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `analyzer/rof2check.py`, its tests

- [x] 2. Export the three builds
  - Card: [cards/02-exports.md](cards/02-exports.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: this slice's cards and `archive.md`, its section in `docs/acceptance/LOOKS.md`

- [x] 3. HUMAN: load them in the client
  - Card: [cards/03-load.md](cards/03-load.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-3, P-9), this slice
  - Where: MAIN checkout
