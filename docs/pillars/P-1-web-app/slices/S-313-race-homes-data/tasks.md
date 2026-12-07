# Tasks — S-313 Race homes data (roadmap step 313)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-313-race-homes-data/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Move the table
  - Card: [cards/01-move.md](cards/01-move.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/expand.py, rules/topology/themes.toml (a `[races]` table), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
