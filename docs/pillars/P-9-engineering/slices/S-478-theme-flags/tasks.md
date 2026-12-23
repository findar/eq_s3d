# Tasks — S-478 A name test becomes a flag (roadmap step 478)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-478-theme-flags/<n>`.

Expected merges into master: 1, the step branch `agent/s478` (tasks 1 to 8); at 2 the phase stops and reports. The lead makes the step branch from master after step 477's batch is green ([`design.md`](design.md#running-the-tasks)). The tasks run in order on that one branch, one `Move:` commit each; none re-records the corpus. Task 7 edits a file phase 5 holds and starts only on the lead's word ([`requirements.md`](requirements.md#held-files)); without it the lead drops it. Task 3 starts only when the lead has settled [step 424](../../../P-5-look-and-feel/slices/S-424-liquid-test-zone/tasks.md)'s claim on `generators/liquid_looks.py`. No look: [`requirements.md`](requirements.md#not-in-this-step).

## Tasks

- [x] 1. The loader takes what a theme has
  - Card: [cards/01-loader.md](cards/01-loader.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `ai/themes.py`, `rules/_templates/themes.toml`, `generators/theme_rules.py`, `tests/test_theme_files.py`

- [x] 2. The 12 theme files say what each theme has
  - Card: [cards/02-files.md](cards/02-files.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `rules/themes/`, `tests/test_theme_files.py`

- [x] 3. The liquid looks are read from the theme files
  - Card: [cards/03-liquids.md](cards/03-liquids.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/liquid_looks.py`

- [x] 4. Lava, islands, pools and the cave's light are read from the theme files
  - Card: [cards/04-lava-pools.md](cards/04-lava-pools.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: `generators/semantics.py`, `generators/wilderness/matrix.py`

- [x] 5. The pairs of Purposes, the dug themes and the profile are read from the theme files
  - Card: [cards/05-purposes.md](cards/05-purposes.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: `generators/districts.py`, `ai/expand.py`

- [x] 6. The ladder's wood is read from the theme files
  - Card: [cards/06-wood.md](cards/06-wood.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: `generators/ladder.py`

- [x] 7. The digging races are read from the theme files
  - Card: [cards/07-digging.md](cards/07-digging.md)
  - Type: agent · Size: S · Depends: 6
  - Owns: `generators/geometry.py` (`PIT_HOME`, `digging_races` and `_digging_races` only), `generators/shapes/pits.py` (its docstring's one mention of `PIT_HOME`)

- [x] 8. The test checks what the theme has; the probe; the format settled
  - Card: [cards/08-test.md](cards/08-test.md)
  - Type: agent · Size: S · Depends: 6
  - Owns: `tests/test_add_theme.py`, `tests/fixtures/themes/made_up.toml`, `tests/test_theme_files.py` (the made-up fixture's test only), this slice's `archive.md`

- [ ] 9. Close
  - Card: [cards/09-close.md](cards/09-close.md)
  - Type: agent · Size: S · Depends: 8
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
