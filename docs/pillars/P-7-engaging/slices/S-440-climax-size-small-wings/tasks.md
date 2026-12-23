# Tasks — S-440 Climax size and small-zone wings (roadmap step 440)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-440-climax-size-small-wings/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The climax takes the climax's sizes
  - Card: [cards/01-climax-size.md](cards/01-climax-size.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the graph engine's room sizes and the climax move: `generators/layout_engine.py`, `generators/embed.py` if the size trade lives there, their tests; goldens re-recorded

- [x] 2. Small zones keep their wings
  - Card: [cards/02-small-wings.md](cards/02-small-wings.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: the wing claim: `generators/topology/wings.py`, its tests (`tests/test_topology_wings.py`); room fixtures re-recorded

- [x] 3. Docs, preview and the clearance test follow the claim
  - Card: [cards/03-docs-preview.md](cards/03-docs-preview.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `docs/TOPOLOGY_RULES.md`, `generators/topology/preview.py`, `scripts/topology_rules.py`, `tests/test_corridor_clearance.py`, their tests

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: its section in docs/acceptance/LOOKS.md

- [x] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [x] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 7
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout

- [x] 7. The climax trade keeps Winding and leaves no giant plain room
  - Card: [cards/07-trade-side-effects.md](cards/07-trade-side-effects.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: the climax draws: `generators/layout_engine.py`, `tests/test_winding_control.py`, `tests/test_pillar_height.py`; goldens and room fixtures re-recorded
