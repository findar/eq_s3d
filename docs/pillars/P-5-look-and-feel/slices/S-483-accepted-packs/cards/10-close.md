# 10 — Close

Index entry: [`tasks.md`](../tasks.md) task 10.

## Goal
The integration step, from the MAIN checkout: trackers; P-5's `DESIGN.md` (asking for a committed pack, the staleness check and how a stale picture is cleared, the baseline page); [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md)'s Textures row (the asked pack goes first); the Done row; the waiting row for 483.1; the held-files line of [`AGENTS.md`](../../../../../../AGENTS.md) if it named this step.

## Done when
- [ ] The lead's batch (gate and full) over the merges passes, with `tests/test_pack_ledger.py` and `tests/test_pack_baseline.py` in it.
- [ ] `python scripts/equiv.py check` (the whole corpus, under `python scripts/heavy.py run`) is all the same over the step's merges, and `python scripts/check_commits.py <range>` is clean: no commit of the step changed `tests/fixtures/equiv/`.
- [ ] The site has the step's commit, and the smoke run of its deploy passed.
- [ ] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` are clean.

## Result

