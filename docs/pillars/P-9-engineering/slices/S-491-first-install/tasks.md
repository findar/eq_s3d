# Tasks — S-491 First install (roadmap step 491)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-491-first-install/<n>`.

No build changes, so no corpus and no gate run.

Expected merges into master: 2, one a task.

## Tasks

- [x] 1. It installs, and GitHub proves it
  - Card: [cards/01-install.md](cards/01-install.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `pyproject.toml` (new), `scripts/check_install.py` (new), `tests/test_install.py` (new), `.github/workflows/install.yml` (new), `main.py` (`cmd_edit` only), README.md

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/REARCHITECTURE.md, this slice
  - Where: MAIN checkout

- [x] 3. What is early says so
  - Card: [cards/03-early.md](cards/03-early.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/zone_types.py`, `main.py` (the help line of `--zone-type`), `web/src/main.ts`, `web/src/api.ts`, `web/index.html`, README.md, `tests/test_server.py`, `tests/test_wilderness_build.py`
