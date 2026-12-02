# Tasks — S-121 Cut moves (roadmap step 121)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-121-cut-moves/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Stacked and Group moves
  - Card: [cards/01-moves.md](cards/01-moves.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/placement.py (the stacked and Group moves only), generators/builder.py (the drop path only), their tests

- [ ] 2. Local moves and their proof
  - Card: [cards/02-local.md](cards/02-local.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py (`cuts_nothing_new` only), server/app.py and generators/decor/room_view.py (the reroll's move only), their tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
