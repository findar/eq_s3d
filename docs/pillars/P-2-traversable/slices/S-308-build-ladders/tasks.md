# Tasks — S-308 Build ladders (roadmap step 308)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-308-build-ladders/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Choose ladders
  - Card: [cards/01-choose.md](cards/01-choose.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/ladders.py (new), generators/zone_spec.py (a ladder record), generators/builder.py (the choice hook and the sidecar's ladder list only), tests/test_ladders_build.py (new)

- [x] 2. Build the ladder
  - Card: [cards/02-build.md](cards/02-build.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (a ladder corridor's ends only), generators/builder.py (placing the model), generators/ladder.py, tests/test_ladders_build.py

- [x] 3. Gate climbs
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`find_climbs`), the module that merges the gate's links (the climb link only), tests/test_ladders_build.py

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-308-build-ladders.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
