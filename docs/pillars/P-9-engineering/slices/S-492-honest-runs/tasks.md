# Tasks — S-492 Test runs that mean something (roadmap step 492)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-492-honest-runs/<n>`.

Expected merges into master: 4, one a task.

## Tasks

- [ ] 1. Clock tests alone, and one command a tier
  - Card: [cards/01-tiers.md](cards/01-tiers.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `tests/conftest.py`, `pytest.ini`, `scripts/tier.py` (new), `tests/test_tier.py` (new), `tests/pbt_helpers.py` (`_probe_uncovered`), and the marker's line on the tests the card names

- [ ] 2. The whole suite on GitHub every night
  - Card: [cards/02-nightly.md](cards/02-nightly.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `.github/workflows/nightly.yml` (new), `.github/workflows/tests.yml`, `tests/conftest.py`, `tests/parts.json` (new), `scripts/ci_report.py`, `scripts/tier.py`, `tests/test_tier.py`

- [ ] 3. A corpus case says what it is there for
  - Card: [cards/03-corpus.md](cards/03-corpus.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/equiv.py`, `tests/test_equiv.py`, `tests/fixtures/equiv/dungeon_junction.json`

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 5
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/LESSONS.md, this slice
  - Where: MAIN checkout

- [ ] 5. The same draws in every run
  - Card: [cards/05-draws.md](cards/05-draws.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `tests/conftest.py`, `tests/test_same_draws.py` (new), `tests/test_outline_contract.py`, `generators/outline.py`
