# Archive — S-492 Test runs that mean something

## What landed

| Task | Commit | What |
|---|---|---|
| 7 | `497953b2` | Two small runs share the machine, and every run gets it in the order it asked |
| 1 | `d5f31f2d`, `956464ed` | Tests that read a clock are marked `timed` and run alone |
| 6 | `378fbbba` | `scripts/tier.py`: one command a tier, one summary, one line in a log with the commit |
| 5 | `3d6ab157`, `0be9ff70`, `5b59e383` | Random-draw tests try the same cases in every run; two old faults they had hidden are mended |
| 2 | `986b0deb`, `e2a30aa2` | The whole suite on GitHub every night and on a pushed tag, in 8 parts, with one verdict |
| 3 | `606281cd`, `5876c80a`, `90ab9b3e` | Each of the corpus's 47 cases names what its build must hold; a build that lacks it, or that a gate refuses unsaid, isn't recorded |
| — | `ac93a475` | Nine room recordings, stale since steps 493 to 502, made again. `scripts/record_rooms.py --check` says when one is; no quick test does |

## Decisions

1. Opening (2026-12-25): a time limit is kept as it is and moved to where it can be measured. Widening it would hide the slowdown it is there to catch.
2. Opening (2026-12-25): GitHub's nightly run becomes the full run a slice closes on, with the tests that need an EverQuest install run here. The machine here is the owner's.
3. 2026-12-25: a checker read the output of 34 red full runs. Its counts replace those of the six kept logs in the introduction, and its finding on random draws is task 5.
4. Task 7: `pytest.ini` adds `-n auto`, so `heavy.py run --small` refuses a pytest command with no `-n`: let through, it would start nine processes beside another run. The card had it the other way round.
5. Task 3: a corpus case's `holds` checks read the written spec, sidecar and file hashes. A new or re-seeded case names at least one check in `HOLDS`; `equiv.py stable` prints what a candidate lacks.
6. Task 1: run `-m timed` with `-n 0` only; their wider limits for parallel runs are gone. A `settings()` with its own `suppress_health_check` replaces the profile's, so it must name `too_slow` too.
7. Task 6: `tier.py` takes the lock itself; `heavy.py run -- python scripts/tier.py <tier>` also works, but not with `--small`, and not from a `heavy.py` older than task 6, which would wait for itself. Each run's junit files are `output/tiers/<tier>.parallel.xml` and `.timed.xml`.
8. Task 5: a random-draw test now draws from the constants of the whole product, so a change to any product constant can change the draws of every such test. A new failure after a product change may be an old fault; run its printed example on the commit before.
9. Task 2: after a full run, `python scripts/tier.py parts` rewrites `tests/parts.json` from it. The nightly verdict counts a skip as wanting an install only if its message holds `EQ_PATH` or `RoF2 install`, so a new such skip must say one of them.
10. Task 2 (2026-12-29): the corpus's exact hashes can't match across Windows versions (last digits, everywhere), so the night run needs a comparison that rounds; `tint_ice` alone is a tie, in `boulder.py`'s `_lace`, and its mend re-records builds.
11. Task 2 (2026-12-29): no rounded comparison. The exact corpus stays a check of the home machine, run in each batch. The night run builds the cases too, and fails if one can't be built, is refused or lacks what it `holds`; a differing hash there is named in a notice and fails nothing.

## Follow-ups

## Notes
