# Tasks — S-64 Test hygiene (roadmap step 64)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-64-test-hygiene/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. PFS entry reads
  - Card: [cards/01-pfs.md](cards/01-pfs.md)
  - Type: agent · Size: S · Depends: —
  - Owns: core/pfs.py, tests/test_pfs*.py

- [x] 2. Order and thorough failures
  - Card: [cards/02-order.md](cards/02-order.md)
  - Type: agent · Size: M · Depends: —
  - Owns: tests/test_versions.py, the two thorough tests' files, ai/ (only if the planner is the cause), server/app.py (only if version state is the cause)

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
