# 4 — Measure the gate pass rate and generate time

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-461-Req-4](../requirements.md#s-461-req-4). 50 fresh seeds per zone type through `generate_validated`, at the page's defaults. The last numbers are from 2026-11-27.

## Done when
- [x] The table (zone type, first-attempt passes of 50, median and worst time) is in [`archive.md`](../archive.md), with the command that made it.

## Pitfalls
- Under `scripts/heavy.py`, and alone: another heavy run spoils the times.
- List the seeds, so a later phase can compare the same ones.

## Result
✔ 200 of 200 passed on the first build; the table is in the archive
