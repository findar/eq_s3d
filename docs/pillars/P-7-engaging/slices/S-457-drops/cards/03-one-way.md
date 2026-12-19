# 3 — One way past a point

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-457-Req-3](../requirements.md#s-457-req-3). Replace strong connectivity with the shared reach rule ([design](../design.md#one-way-past-a-point)): every room reached from the entrance, and a climax reachable from every room. The gate (`analyzer/traverse.py`: its backward flood starts from the climax rooms, `STRANDED` becomes a "trapped" failure) and the layout (`_strongly_connected` becomes that rule) use one definition. `_place_drops` tries a fit that keeps strong connectivity first; a drop kept only under the new rule is listed in the sidecar's `oneway` (corridor ids). Tests: a drop into a pocket with no climax beyond still fails the gate and is refused by the layout; a one-way zone whose climax is reachable from every room passes; the share of one-way drops over seeds 0-39 (in the commit).

## Done when
- [x] `python -m pytest tests/test_drops.py tests/test_graph_drops.py tests/test_traverse*.py -q` green.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). This changes the walk gate's rule: move each `stranded` assertion to `trapped` with a case that still fails, never just delete it.
- A zone whose pacing marked no climax keeps strong connectivity.

## Result
✔ d2150854, 8402d77f · 299 passed; quick ✔ 6084 passed; gate b079b678 ✔; full 7e57dead ✔ (fixes in agent/s457fix; the 45 left are the doorway-frames and wing-layers commits')
