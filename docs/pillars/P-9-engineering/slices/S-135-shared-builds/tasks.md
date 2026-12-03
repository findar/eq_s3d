# Tasks — S-135 Shared builds (roadmap step 135)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-135-shared-builds/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Measure and share
  - Card: [cards/01-share.md](cards/01-share.md)
  - Type: agent · Size: M · Depends: —
  - Owns: tests/conftest.py (a build log and the shared cache only), the test files whose builds move onto it, scripts/ (one build-log report script), their tests

- [x] 2. The rule
  - Card: [cards/02-rule.md](cards/02-rule.md)
  - Type: agent · Size: S · Depends: —
  - Owns: AGENTS.md (the Tests section only)

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
