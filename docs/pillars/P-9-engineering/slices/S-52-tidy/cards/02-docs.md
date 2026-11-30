# 2 — Stale comments and ZG-Req-33

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-52-Req-2](../requirements.md#s-52-req-2) and [S-52-Req-3](../requirements.md#s-52-req-3). Fix the three stale
comments (lines 57, 123 and 181 when filed; check them against the markers today). Write ZG-Req-33, the `cave`
Purpose, from what [P-5 DESIGN](../../../../P-5-look-and-feel/DESIGN.md) and the code say it does, in the umbrella's
format, and add its traceability row.

## Done when
- [ ] `python scripts/check_links.py` and `python scripts/task_status.py --check` clean; the `#introduction` links
      that stood in for ZG-Req-33 point at its own anchor.
- [ ] The test file's tests unchanged (`git diff` shows comments only).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Requirement IDs and links: [STYLE](../../../../../STYLE.md).

## Result

✔ 9a6b768e, 37965659 · 4778 passed (full)
