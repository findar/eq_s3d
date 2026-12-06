# Tasks — S-293 Rebuild keeps edits (roadmap step 293)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-293-rebuild-keeps-edits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Keep the edits
  - Card: [cards/01-keep.md](cards/01-keep.md)
  - Type: agent · Size: M · Depends: —
  - Owns: server/app.py (the rebuild route's plan source only), generators/rebuild.py if the plan comes from there, their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
