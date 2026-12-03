# Tasks — S-130 Gate failures (roadmap step 130)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-130-gate-failures/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Intrusion continuity
  - Card: [cards/01-continuity.md](cards/01-continuity.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the code each failure's root cause is in (name it in the commit), a regression test per seed

- [ ] 2. Cave seam
  - Card: [cards/02-seam.md](cards/02-seam.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the code the failure's root cause is in (name it in the commit), a regression test

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
