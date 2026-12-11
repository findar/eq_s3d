# Tasks — S-380 Typed room swap (roadmap step 380)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-380-typed-room-swap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Swap in typed rooms
  - Card: [cards/01-swap.md](cards/01-swap.md)
  - Type: agent · Size: M · Depends: —
  - Owns: rules/decor/rooms.toml (the typed rooms' lines), generators/decor/placement.py only if a typed room can't inherit the swap, their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-380-typed-room-swap.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
