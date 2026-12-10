# Tasks — S-400 Template parts (roadmap step 400)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-400-template-parts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Hewn rooms from template parts; shape list from the rules
  - Card: [cards/01-parts.md](cards/01-parts.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/outline.py` (the facet room), `generators/shape_templates.py`, `generators/topology/graph.py` (`SHAPES`), `docs/TOPOLOGY_RULES.md`, their tests; goldens and room fixtures only if they move

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
