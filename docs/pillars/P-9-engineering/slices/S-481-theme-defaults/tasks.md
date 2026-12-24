# Tasks — S-481 A default for a theme with no row (roadmap step 481)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-481-theme-defaults/<n>`.

Expected merges into master: 1, the step branch `agent/s481` (tasks 1 to 4); at 2 the phase stops and reports. The lead makes the step branch from master ([`design.md`](design.md#running-the-tasks)). The tasks run in order on that one branch, one `Move:` commit each; none re-records the corpus. No look: [`requirements.md`](requirements.md#not-in-this-step).

## Tasks

- [x] 1. The purposes file names its default, and the loader gives it
  - Card: [cards/01-purposes.md](cards/01-purposes.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/rooms/purposes.toml`, `generators/purposes.py`, `rules/_templates/purposes.toml`, `tests/test_room_purposes.py`

- [x] 2. The Archetype tables take the default when `semantics` loads
  - Card: [cards/02-archetypes.md](cards/02-archetypes.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/semantics.py` (`_purpose_tables`, `ARCHETYPES`, `DEFAULT_ARCHETYPE`, `_THEME_KIND_TYPES` only), `tests/test_room_purposes.py`

- [x] 3. A check lists the themes that lean on a default
  - Card: [cards/03-check.md](cards/03-check.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/theme_rules.py`, `scripts/theme_defaults.py` (new), `tests/test_theme_files.py`

- [x] 4. The probe; the defaults settled
  - Card: [cards/04-probe.md](cards/04-probe.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: this slice's `archive.md`, `tests/test_add_theme.py` (its docstring only, where a word of it is stale)

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
