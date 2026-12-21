# Tasks — S-461 Safety nets (roadmap step 461)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-461-safety-nets/<n>`. A `Type: human` task waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The part map and the import checker
  - Card: [cards/01-part-map.md](cards/01-part-map.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/parts.toml`, `scripts/check_parts.py`, `tests/test_check_parts.py`

- [x] 2. The equivalence corpus
  - Card: [cards/02-corpus.md](cards/02-corpus.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/equiv.py`, `tests/fixtures/equiv/`, `tests/test_equiv.py`

- [x] 3. The commit check
  - Card: [cards/03-commit-check.md](cards/03-commit-check.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `scripts/check_commits.py`, `scripts/install_hooks.py`, `tests/test_check_commits.py`

- [x] 4. Measure the gate pass rate and generate time
  - Card: [cards/04-pass-rate.md](cards/04-pass-rate.md)
  - Type: agent · Size: S · Depends: —
  - Owns: this slice's `archive.md`, `scripts/gate_pass_rate.py`

- [x] 5. The quick tier on every push
  - Card: [cards/05-ci.md](cards/05-ci.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `.github/workflows/tests.yml`, `requirements-dev.txt`, `scripts/ci_report.py`, tests that fail only for want of an install

- [x] 6. A linter and a type check on core
  - Card: [cards/06-lint.md](cards/06-lint.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: `ruff.toml`, `mypy.ini`, `scripts/lint.py`, `scripts/lint_baseline.json`, `.github/workflows/tests.yml`, `requirements-dev.txt`

- [x] 7. A fresh session checks the phase
  - Card: [cards/07-phase-check.md](cards/07-phase-check.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6
  - Owns: this slice's `archive.md`

- [x] 9. Close the holes the phase check found
  - Card: [cards/09-holes.md](cards/09-holes.md)
  - Type: agent · Size: M · Depends: 7
  - Owns: `scripts/equiv.py`, `scripts/check_commits.py`, `scripts/check_parts.py`, `scripts/parts.toml`, `scripts/lint.py`, `tests/fixtures/equiv/`, their tests, `.github/workflows/tests.yml`

- [x] 8. Close
  - Card: [cards/08-close.md](cards/08-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 7, 9
  - Owns: ROADMAP.md, OPEN.md, AGENTS.md ("The re-architecture"), docs/pillars/P-9-engineering/, this slice
  - Where: MAIN checkout
