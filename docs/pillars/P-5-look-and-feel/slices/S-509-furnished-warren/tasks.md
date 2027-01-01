# Tasks — S-509 A furnished warren (roadmap step 509)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-509-furnished-warren/<n>`.

Tasks 1, 2, 4 and 5 are `Behaviour:` changes; whoever lands second records again. Expected merges into master: 5.

## Tasks

- [x] 1. Decorations show their pictures
  - Card: [cards/01-pictures.md](cards/01-pictures.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `exporters/gltf/preview.py`, `exporters/gltf/__init__.py`, `web/src/` (how a decoration is drawn), their tests; the corpus and pins, re-recorded

- [x] 2. Flames that add light and flicker
  - Card: [cards/02-flames.md](cards/02-flames.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `packs/gltf.py`, `packs/__init__.py`, `scene/` (a material that adds), `exporters/eq/`, `exporters/gltf/`, `web/src/` (the same), their tests; the corpus and pins, re-recorded

- [x] 3. The accepted pieces as a pack
  - Card: [cards/03-pack.md](cards/03-pack.md)
  - Type: agent · Size: M · Depends: —
  - Waits: the art session, which writes the pipeline's `deliver`
  - Owns: `packs/painted_props/`, its rows in `CREDITS.md`

- [ ] 4. Accepted pieces first, stand-ins last
  - Card: [cards/04-which-packs.md](cards/04-which-packs.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: `generators/builder.py` (which packs a build reads), `generators/decor/catalogue.py`, `generators/decor/placement.py` (a model's choice), their tests; the corpus and pins, re-recorded

- [ ] 5. What a warren holds
  - Card: [cards/05-warren.md](cards/05-warren.md)
  - Type: agent · Size: M · Depends: 4
  - Owns: `rules/decor/`, `generators/decor/catalogue.py` (the sets), their tests; the corpus and pins, re-recorded

- [ ] 6. Look: a warren lived in
  - Card: [cards/06-look.md](cards/06-look.md)
  - Type: human · Size: S · Depends: 1, 2, 5

- [ ] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6
  - Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-5), this slice
