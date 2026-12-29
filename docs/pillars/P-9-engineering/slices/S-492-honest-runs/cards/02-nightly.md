# 2 — The whole suite on GitHub every night

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-492-Req-3](../requirements.md#s-492-req-3): a workflow, `nightly.yml`, runs what the quick tier leaves out as well, split over GitHub's machines, and gives one verdict.

## Done when
- [x] `--part <k>/<n>` in [`tests/conftest.py`](../../../../../../tests/conftest.py) keeps the test files of part k. Files are dealt by their recorded seconds, longest first, each to the part with the least so far; a file with no record counts as the middle value. The parts are the same on every machine, none overlaps another, and together they are everything. A test holds all of it.
- [x] `tests/parts.json` holds each file's seconds, written by a small command from a run's junit file (in `scripts/tier.py`). No junit file from an earlier run was kept, so the first one comes from a run of your own. `scripts/tier.py` gives each of its two parts its own junit file, and the command that writes `parts.json` reads both.
- [x] `.github/workflows/nightly.yml`: every night at 08:00 UTC, by hand, and on a pushed tag `batch-*`; not at night when master has not moved since the last green one. windows-latest, Python 3.13, `OPENBLAS_CORETYPE: Haswell`, set up as [`tests.yml`](../../../../../../.github/workflows/tests.yml) is. Jobs: the full suite in 8 parts (`-n 4 -m "not timed" --part k/8`), at most 90 minutes each, a failed part stopping no other; and `python scripts/equiv.py check --fast`.
- [x] A last job, which runs whatever happened, reads every part's junit file and puts on the run, as annotations ([`scripts/ci_report.py`](../../../../../../scripts/ci_report.py)): the failures by name; how many passed; and the tests that skipped for want of an EverQuest install (their message names `EQ_PATH` or `RoF2 install`; a test holds both wordings), with the one command that runs just those here. It fails if any part failed, broke off or sent no file.
- [x] `tests.yml`'s quick tier leaves out `timed` too, and stays one command.
- [x] It asks for `contents: read` only, and uses only actions `tests.yml` already uses, plus `actions/upload-artifact` and `actions/download-artifact`.
- [x] Proven as far as it can be here: each part's collected count, their sum against the whole, and part 1 run under the lock with `-n 4`. The lead pushes the tag after the merge and reads the first run; fixing what it shows is part of this task.
- [x] `python scripts/tier.py quick`.
- [x] The night's corpus job fails only when a case can't be built, is refused, has no record or lacks what it `holds`; a differing hash there is named in a notice and fails nothing ([decision 11](../archive.md#decisions)). A flag of `scripts/equiv.py check` says so, a test holds it, and `check` without the flag is as it was.

## Pitfalls
- A machine there has 4 cores and 16 GB, and is slower than this one: a full run here is about 36,000 processor-seconds.
- The recorded hashes match there only with `OPENBLAS_CORETYPE` set before Python starts ([`docs/LESSONS.md`](../../../../../LESSONS.md#environment--tooling-windows--powershell), "Environment / tooling").
- Some tests read a neighbour's built zone (`shared_results`): splitting by file keeps that right, splitting inside a file does not.
- A scheduled workflow runs from master's own copy of the file: it does nothing until it is merged.

## Result

`986b0deb` · quick 7182 passed; part 1 of 8 809 passed (17 min); parts 9640 of 9640; fast corpus 38 of 38. Open: the first run on GitHub (lead).
First run: the suite passed, 36 of 38 corpus cases the same; the two others are explained (archive decision 10), not yet mended.
`e2a30aa2`: the whole run over `9688b873` is green, 9586 passed; its notice names the two cases.
