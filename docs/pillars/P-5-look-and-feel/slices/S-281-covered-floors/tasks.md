# Tasks — S-281 Covered floors (roadmap step 281)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-281-covered-floors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Covered texture
  - Card: [cards/01-covered.md](cards/01-covered.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/textures/library.py (a covered surface and the rim's picture), its tests

- [x] 2. Breach bands
  - Card: [cards/02-breach.md](cards/02-breach.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: the room floor's material pick at a breach door (find where a floor face takes its material; name the file in the commit), its tests

- [x] 3. Ruin bands
  - Card: [cards/03-ruin.md](cards/03-ruin.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: the room floor's material pick for a `ruined` or `abandoned` District (the same file as task 2), its tests

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-281-covered-floors.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
