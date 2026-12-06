# 1 — Keep the edits

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-293-Req-1](../requirements.md#s-293-req-1). When a version made by an edit is rebuilt with a new `rooms_seed` (or `decor_seed`), build from that version's edited plan (purposes, locks, sizes) instead of planning again from the original request.

## Done when
- [x] A test: edit a zone (a purpose change and a lock), rebuild it with a new `rooms_seed`, and the new version keeps both edits while its rooms change; an unedited version rebuilds as before; the server, edit and rebuild tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 18's archive (decision 10); step 16's archive.

## Result
✔ f59639e0 · edit/rebuild/server files 341 passed; quick ✔ 4858 passed; gate and full: lead batch; full ✔ 6670 passed (lead batch `0d4c9e78`)
