# Tasks — S-477 One file per theme (roadmap step 477)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-477-theme-files/<n>`.

Expected merges into master: 1, the step branch `agent/s477` (tasks 1 to 5); at 2 the phase stops and reports. Into the step branch: 2, one each for tasks 3 and 4. The lead makes the step branch from master after `agent/s476` is merged ([`design.md`](design.md#running-the-tasks)). Task 1 then task 2, on the step branch. Then tasks 3 and 4 side by side (disjoint `Owns`), each on its own branch from the step branch. Then task 5 on the step branch. Every commit is a `Move:`; none re-records the corpus. No task edits a file phase 5 holds. No look: [`requirements.md`](requirements.md#not-in-this-step).

## Tasks

- [x] 1. The theme loader
  - Card: [cards/01-loader.md](cards/01-loader.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `ai/themes.py` (new), `scripts/parts.toml`, `tests/test_theme_files.py` (new)

- [x] 2. The 12 theme files and the rule editor's entry
  - Card: [cards/02-files.md](cards/02-files.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `rules/themes/` (new), `rules/_templates/themes.toml` (new), `generators/theme_rules.py` (new), `generators/rule_refs.py` (the `themes` row of `STAGES` only), `scripts/parts.toml`, `tests/test_theme_files.py`

- [x] 3. The palette tables are built from the theme files
  - Card: [cards/03-palettes.md](cards/03-palettes.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/semantics.py`, `ai/__init__.py` (`plan_to_spec` imported on first use, to break the import cycle; nothing else)

- [x] 4. The theme recipe rows are read from the theme files
  - Card: [cards/04-recipes.md](cards/04-recipes.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `styles/texture_recipes.json`, `generators/textures/recipes.py`, `tests/test_texture_recipes.py`

- [x] 5. The test checks the surfaces; the probe; the format settled
  - Card: [cards/05-test.md](cards/05-test.md)
  - Type: agent · Size: S · Depends: 3, 4
  - Owns: `tests/test_add_theme.py`, `tests/fixtures/themes/made_up.toml`, this slice's `archive.md`

- [x] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
