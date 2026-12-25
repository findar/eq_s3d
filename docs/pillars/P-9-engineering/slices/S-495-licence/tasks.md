# Tasks — S-495 One licence, and its notices (roadmap step 495)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-495-licence/<n>`.

No build changes, so no corpus and no gate run. The owner's answers are in [`archive.md`](archive.md#decisions), decision 3.

Expected merges into master: 1. Tasks 1, 2 and 3 share a branch, a commit each.

## Tasks

- [ ] 1. Our own code, all of it
  - Card: [cards/01-own-code.md](cards/01-own-code.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `core/terrain_dat.py`, `tests/test_terrain_dat.py`, `tests/test_sqlexport.py` (`_eqemu_heading` and the docstring of the test that calls it), `scripts/stair_survey.py`, `scripts/ladder_survey.py`, `scripts/stair_well_survey.py` (docstrings only), `generators/field/noise.py` (one comment), CREDITS.md (one row)

- [ ] 2. The licence, written in
  - Card: [cards/02-licence.md](cards/02-licence.md)
  - Type: agent · Size: S · Depends: 1, S-491/1
  - Owns: `LICENSE` (new), README.md, CREDITS.md, `pyproject.toml`, `scripts/parts.toml` (the mushrooms' line), `packs/stayretro_mushrooms/` (removed), `tests/` (only what names that pack)

- [ ] 3. The notices travel with the code
  - Card: [cards/03-notices.md](cards/03-notices.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `scripts/build_pages.py`, `web/index.html`, `scripts/check_install.py`, `tests/test_pages_bundle.py` (new), `.github/workflows/pages.yml` (the list of paths)

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
