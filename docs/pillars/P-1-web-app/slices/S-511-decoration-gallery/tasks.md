# Tasks — S-511 The decorations page (roadmap step 511)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-511-decoration-gallery/<n>`.

Expected merges into master: 1.

## Tasks

- [ ] 1. The page
  - Card: [cards/01-page.md](cards/01-page.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `web/decorations.html`, `web/src/decorations.ts`, `web/src/decorations.css`, `web/src/scene.ts` (only to share how a flame is drawn), `web/vite.config.ts`, the links in `web/textures.html`, `web/rules.html` and `web/index.html`, `scripts/pages_smoke.py`, a script that lists the pieces, its test, `docs/acceptance/LOOKS.md`

- [ ] 2. Look: the page
  - Card: [cards/02-look.md](cards/02-look.md)
  - Type: human · Size: S · Depends: 1

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-1), this slice
