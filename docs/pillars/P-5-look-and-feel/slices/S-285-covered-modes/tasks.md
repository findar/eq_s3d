# Tasks — S-285 Covered modes (roadmap step 285)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-285-covered-modes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Recipe and manifest
  - Card: [cards/01-modes.md](cards/01-modes.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/textures/ (the recipe path for a covered name; not library.py, which step 284 owns), generators/builder.py (`texture_manifest`'s covered entries only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
