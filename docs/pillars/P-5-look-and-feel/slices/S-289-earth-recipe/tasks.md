# Tasks — S-289 Earth recipe (roadmap step 289)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-289-earth-recipe/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Paint earth
  - Card: [cards/01-earth.md](cards/01-earth.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/textures/recipes.py and generators/textures/procedural.py (an earth family only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
