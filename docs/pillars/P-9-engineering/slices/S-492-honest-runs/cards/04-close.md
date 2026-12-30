# 4 — Close

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
The integration step, from the MAIN checkout:

- Trackers: the Done row, the slice's row in P-9's `PLAN.md`, its Traceability rows, "Status now" of [P-9-Req-8](../../../PLAN.md#p-9-req-8), [P-9-Req-9](../../../PLAN.md#p-9-req-9) and [P-9-Req-10](../../../PLAN.md#p-9-req-10).
- P-9's [`DESIGN.md`](../../../DESIGN.md): the tiers, `timed`, the log, the nightly run, what a corpus case holds.
- [`AGENTS.md`](../../../../../../AGENTS.md): "Tests" gives the one command a tier; "Batched gate and full runs" says the full run is GitHub's nightly, plus the tests that need an install here; "Closing a slice" says a slice closes on a run with no failure, named by its commit, and that a failure that passes alone is still a failure to explain.
- [`docs/LESSONS.md`](../../../../../LESSONS.md): the note on random draws loses its workaround.

## Done when
- [x] One nightly run is green on master, and one `python scripts/tier.py full` here has no failure.
- [x] The four doc checks report no new problem.

## Pitfalls
- None.

## Result
✔ here, over `6f48fe38`: `tier.py full` 9710 passed, 0 failed, and the corpus 48 of 48 the same; on GitHub, over `c65eaaf4`: 9652 passed, 0 failed.
