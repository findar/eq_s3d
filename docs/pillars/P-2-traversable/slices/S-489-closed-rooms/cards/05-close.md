# 5 — Close

Index entry: [`tasks.md`](../tasks.md) task 5.

## Goal
The integration step, from the MAIN checkout:

- Trackers: the Done row, the slice's row in P-2's `PLAN.md`, its Traceability row.
- P-2's [`DESIGN.md`](../../../DESIGN.md): what the closed check asks, what it leaves out, and that a build is refused by it. [`docs/ARCHITECTURE.md`](../../../../../ARCHITECTURE.md)'s module map gains `analyzer/closed.py`.
- [P-5-378](../../../../P-5-look-and-feel/OPEN.md#p-5-378) and [P-5-410](../../../../P-5-look-and-feel/OPEN.md#p-5-410) closed against this step.
- `F:\Dev Projects\eq_s3d-scratch\evaldraw\` is kept until [step 498](../../../../P-5-look-and-feel/slices/S-498-blind-look/tasks.md) closes: the next blind look is measured against its zones.

## Done when
- [x] The lead's batch (gate and full) over the merges passes.
- [x] `python scripts/task_status.py --check`, `python scripts/roadmap_slices.py --check`, `python scripts/open_summary.py --check` and `python scripts/check_links.py` report no new problem.

## Pitfalls
- The commit check over the step's range: `python scripts/check_commits.py <range>`.

## Result

✔ batch over `6ac2677d` · gate 889 passed, 10 expected failures; full 9017 passed and 6 failed, mended in `5fcca166` and `7ec82daa`
