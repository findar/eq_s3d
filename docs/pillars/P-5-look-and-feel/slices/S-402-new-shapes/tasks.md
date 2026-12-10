# Tasks — S-402 New shapes (roadmap step 402)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-402-new-shapes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Part numbers as bands
  - Card: [cards/01-bands.md](cards/01-bands.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/shape_templates.py`, `generators/outline.py` (only where a room draws its template's numbers), the `rules/shapes/templates.toml` header, `docs/TOPOLOGY_RULES.md` ("Shape templates"), `tests/test_shape_templates.py`

- [ ] 2. Dog bone, T and clover as data, weighted by room kind
  - Card: [cards/02-shapes.md](cards/02-shapes.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `rules/shapes/templates.toml`, `rules/walls/rough.toml`, `rules/walls/hewn.toml`, `rules/walls/built.toml`, `tests/test_outline_contract.py` (cases only, never `KNOWN`); goldens and room fixtures re-recorded

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: docs/acceptance/S-402-new-shapes.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
