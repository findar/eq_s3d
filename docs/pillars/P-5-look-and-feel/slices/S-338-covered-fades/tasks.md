# Tasks — S-338 Covered fades (roadmap step 338)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-338-covered-fades/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Covered floors back
  - Card: [cards/01-back.md](cards/01-back.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/covered.py, the corridor and stair floor material in generators/geometry.py, generators/semantics.py if the abandoned state is lost there, their tests

- [x] 2. Fade from the door
  - Card: [cards/02-fade.md](cards/02-fade.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/covered.py (ruin bands and the door spill), generators/textures/ (the blend's mask) only where the fade needs it, their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-338-covered-fades.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
