# Tasks — S-485 Checks that keep themes in their files (roadmap step 485)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-485-theme-checks/<n>`.

Expected merges into master: 1, the step branch `agent/s485` (tasks 1 to 3); at 2 the phase stops and reports. The lead makes the step branch from master ([`design.md`](design.md#running-the-tasks)). Each task is one commit on that branch; none re-records the corpus. Tasks 2 and 3 are `Move:` commits; task 1 changes a check a move is judged by, so its subject is plain ([`design.md`](design.md#no-build-changes)). The three share no file and none depends on another. No look: [`requirements.md`](requirements.md#not-in-this-step).

## Tasks

- [ ] 1. The part check fails on a theme's name in code
  - Card: [cards/01-check.md](cards/01-check.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/check_parts.py`, `scripts/parts.toml`, `tests/test_check_parts.py`

- [ ] 2. A test holds every theme to every colour role and every surface
  - Card: [cards/02-roles-surfaces.md](cards/02-roles-surfaces.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `tests/test_theme_files.py`

- [ ] 3. A test holds the world mesh the same with and without a pack of texture sheets
  - Card: [cards/03-mesh.md](cards/03-mesh.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `tests/test_pack_sheet_build.py`

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
