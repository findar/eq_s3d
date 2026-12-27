# Tasks — S-492 Test runs that mean something (roadmap step 492)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-492-honest-runs/<n>`.

Expected merges into master: 6, one a task.

## Tasks

- [x] 1. Tests that read a clock have a mark
  - Card: [cards/01-timed.md](cards/01-timed.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `tests/conftest.py`, `pytest.ini`, `tests/pbt_helpers.py` (`floor_boundary_samples`, `_probe_uncovered`), and in any other file under `tests/`: the marker, splitting a test that checks a time and something else, and dropping a wider limit for parallel runs

- [ ] 2. The whole suite on GitHub every night
  - Card: [cards/02-nightly.md](cards/02-nightly.md)
  - Type: agent · Size: M · Depends: 6
  - Owns: `.github/workflows/nightly.yml` (new), `.github/workflows/tests.yml`, `tests/conftest.py`, `tests/parts.json` (new), `scripts/ci_report.py`, `scripts/tier.py`, `tests/test_tier.py`

- [x] 3. A corpus case says what it is there for
  - Card: [cards/03-corpus.md](cards/03-corpus.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/equiv.py`, `tests/test_equiv.py`

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 5, 6, 7
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/LESSONS.md, this slice
  - Where: MAIN checkout

- [ ] 5. The same draws in every run
  - Card: [cards/05-draws.md](cards/05-draws.md)
  - Type: agent · Size: M · Depends: 6
  - Owns: `tests/conftest.py`, `tests/test_same_draws.py` (new), `tests/test_outline_contract.py`, `generators/outline.py`, and, to pin a fault this task finds, the test file that found it

- [ ] 6. One command a tier
  - Card: [cards/06-tier.md](cards/06-tier.md)
  - Type: agent · Size: S · Depends: 1, 7
  - Owns: `scripts/tier.py` (new), `tests/test_tier.py` (new), `scripts/heavy.py`, `.github/workflows/tests.yml` (the pytest line)

- [x] 7. The machine's lock lets small runs share, in the order they came
  - Card: [cards/07-lock.md](cards/07-lock.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `scripts/heavy.py`, `tests/test_heavy.py` (new)
