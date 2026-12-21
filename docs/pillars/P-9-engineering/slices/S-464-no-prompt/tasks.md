# Tasks — S-464 Remove the prompt layer (roadmap step 464)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-464-no-prompt/<n>`. A `Type: human` task waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Nothing a controls build runs calls a planner or an AI
  - Card: [cards/01-builds.md](cards/01-builds.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `ai/expand.py`, `generators/wilderness/biome_resolve.py`, `generators/wilderness/__init__.py`, `generators/textures/`, `scripts/generate_profile.py`, `requirements.txt`, `.env.example`, their tests, `scripts/parts.toml`

- [x] 2. The server and the page work from controls only
  - Card: [cards/02-page.md](cards/02-page.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `server/`, `web/`, their tests, `tests/fixtures/equiv/server_dungeon.json`

- [x] 3. Delete the planners and their tests
  - Card: [cards/03-delete.md](cards/03-delete.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `ai/`, `tests/`, `scripts/parts.toml`, `docs/ARCHITECTURE.md`, `docs/GUIDE.md`

- [x] 4. A fresh session checks the phase
  - Card: [cards/04-phase-check.md](cards/04-phase-check.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: this slice's `archive.md`

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
