# 1 — Compact height grids

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-405-Req-1](../requirements.md#s-405-req-1). Encode a height grid compactly as text: for example each row as runs of a repeated value (flat floor) or as deltas from the row above, at today's rounding. Bump `VERSION`; reading a grid back gives the same array, NaNs included. Keep one room per diffable unit, so a change to one room shows as a change to that room.

## Done when
- [x] Corpus size before and after in the commit, after at most 3 MB; `python scripts/record_rooms.py --check` passes on the re-recorded corpus; a round-trip test: every room of the corpus decodes to the arrays the old format held (load the old files once, before re-recording, and compare).
- [x] The decor tests that read the corpus pass unchanged (`pytest tests/ -k "room_context or decor"`).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- S-352's note in `tests/test_room_context.py` (the mask written once); [`docs/LESSONS.md`](../../../../../LESSONS.md) on `git diff` and PowerShell encodings; never raise the budget.

## Result
✔ 84662b07 · corpus 4.99 → 2.80 MB; quick ✔ 5346 passed; gate and full: lead batch; batch 6bd5145c gate ✔ 855 passed, full ✔ 7592 passed
