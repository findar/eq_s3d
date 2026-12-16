# 1 — Design rule-driven types and features

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-372-Req-1](../requirements.md#s-372-req-1), [S-372-Req-2](../requirements.md#s-372-req-2). Survey where every room type and feature is chosen (semantics.py, room_layouts.py, room_features.py, geometry.py pools and cracks, layout.py entryways and bridges, hidden walls, decor's stalactites), with today's spread per theme over seeds 1-40. Write design.md: the rule schema (a rewrite replacement node's `type` or `types = {shrine = 2, ...}`; a `rules/rooms/features.toml` keyed by type, with `themes`, `races`, `open`/`size` conditions, `chance`, `count`, `at`), how `layouts.toml` folds in, the order rooms are typed and dressed in, a worked lava-forge example (an open room: a chance of a crack, a lava pool crossed by a bridge as its only path, per P-7-161), the migration in small steps, and the tests that hold today's spread.

## Done when
- [x] design.md written with the survey's table (feature, where chosen, today's rate per theme) and the schema with three worked rules; the survey script runs (`python scripts/<name>.py --seeds 1-40`); `python scripts/task_status.py --check` and `python scripts/check_links.py` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- docs/TOPOLOGY_RULES.md (the rule format and its traps); LESSONS: layouts are suggestions, gates never in geometry; the user wants things top down (area map, dungeon, rooms, decor).

## Result
✔ 0c28e31c · quick ✔ 5154 passed; gate and full: lead batch; batch 95e10a91 gate ✔ 815 passed, full ✔ 7367 passed
