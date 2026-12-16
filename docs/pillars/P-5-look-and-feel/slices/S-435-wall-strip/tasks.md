# Tasks — S-435 Wall texture strip (roadmap step 435)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-435-wall-strip/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Find and fix the strip
  - Card: [cards/01-strip.md](cards/01-strip.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the UV code for the faces that make the strip (find them first: likely `generators/geometry.py` or `generators/outline.py`, or a transition piece; name the files in the commit), a test that measures texel scale per wall face

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-435-wall-strip.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
