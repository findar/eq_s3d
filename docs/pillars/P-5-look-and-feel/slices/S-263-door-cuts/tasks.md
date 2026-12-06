# Tasks — S-263 Door cuts (roadmap step 263)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-263-door-cuts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cut where it crosses
  - Card: [cards/01-cuts.md](cards/01-cuts.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (`_corridor_openings` and `_door_planes` only) and the outline throat it feeds (name it in the first commit), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
