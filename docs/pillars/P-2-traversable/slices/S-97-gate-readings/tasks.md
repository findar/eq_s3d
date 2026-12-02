# Tasks — S-97 Gate readings (roadmap step 97)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-97-gate-readings/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Diagonal necks
  - Card: [cards/01-necks.md](cards/01-necks.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`check_features`' walled-off reading only), its tests

- [x] 2. Headroom by area
  - Card: [cards/02-headroom.md](cards/02-headroom.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`_low_headroom` only), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
