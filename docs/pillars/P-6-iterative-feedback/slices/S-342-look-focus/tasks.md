# Tasks — S-342 Look focus (roadmap step 342)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-342-look-focus/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Focus links
  - Card: [cards/01-focus.md](cards/01-focus.md)
  - Type: agent · Size: M · Depends: —
  - Owns: web/src/address.ts, web/src/main.ts, web/src/scene.ts, web/src/panel.ts (a focus toggle), docs/acceptance/README.md (the link format: add `focus=`), their tests

- [ ] 2. Feature gallery
  - Card: [cards/02-gallery.md](cards/02-gallery.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/feature_gallery.py, server/app.py (a gallery route only), web/src/ (a gallery mode in its own new file), their tests

- [ ] 3. Pre-built look links
  - Card: [cards/03-warm.md](cards/03-warm.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/warm_looks.py, server/app.py (reading a warmed build for a link), their tests

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-342-look-focus.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
