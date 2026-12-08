# Tasks — S-100 Shown warm (roadmap step 100)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-100-shown-warm/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Warm on show
  - Card: [cards/01-warm.md](cards/01-warm.md)
  - Type: agent · Size: S · Depends: —
  - Owns: server/app.py (the warm only), web/src/ (the call when a build is shown; name the file), their tests

- [x] 2. Lids
  - Card: [cards/02-lids.md](cards/02-lids.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the Feature mesh writer for pillars and plinths (name it in the first commit), its tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-100-shown-warm.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
