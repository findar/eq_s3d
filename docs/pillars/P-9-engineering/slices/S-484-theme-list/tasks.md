# Tasks — S-484 The list of themes comes from the theme files (roadmap step 484)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-484-theme-list/<n>`.

Expected merges into master: 1, the step branch `agent/s484` (tasks 1 to 3); at 2 the phase stops and reports. The lead makes the step branch from master ([`design.md`](design.md#running-the-tasks)). The tasks are committed in order on that one branch, one `Move:` commit each; none re-records the corpus. Task 2 shares no file with tasks 1 and 3 and depends on neither. No look: [`requirements.md`](requirements.md#not-in-this-step).

## Tasks

- [x] 1. The list is built from the theme files, and the mark comes off
  - Card: [cards/01-list.md](cards/01-list.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `ai/schema.py` (`VALID_DUNGEON_THEMES`, its comment and one import only), `tests/test_add_theme.py` (the mark and the docstring only), `tests/test_theme_files.py`

- [x] 2. Two scripts' written copies take the list
  - Card: [cards/02-scripts.md](cards/02-scripts.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `scripts/rule_feature_survey.py`, `scripts/sweep_themed_navigability.py`

- [x] 3. Tests hold every reader and the page's list to the files
  - Card: [cards/03-readers.md](cards/03-readers.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `tests/test_theme_list.py` (new), `tests/conftest.py` (the setting dropped at its top only)

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
