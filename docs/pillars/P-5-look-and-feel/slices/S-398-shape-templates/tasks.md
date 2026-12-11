# Tasks — S-398 Shape templates (roadmap step 398)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-398-shape-templates/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Templates for today's shapes
  - Card: [cards/01-templates.md](cards/01-templates.md)
  - Type: agent · Size: M · Depends: —
  - Owns: a new `rules/shapes/` file and its loader (a new `generators/shape_templates.py`), `generators/outline.py` (`_score`, `FACET_CUTS`, `SHAPES`), `generators/wall_styles.py` (the shape vocabulary check), their tests; goldens and room fixtures if they move

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
