# Archive — S-184 Loop replay

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `set_topology` records the pair it joined (a `pair` kind), so a replan re-cuts it (`_rejoin`), or the nearest other pair, or warns `edit_not_replayed`; step 180's five zones keep their loop after a `rooms_seed` rebuild and "flatter" | `6019a8a5` |

## Decisions

1. **Loop replay is step 184** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A joined loop replays by its pair, else the nearest other pair (task 1).** The applied `set_topology` names `join: [a, b]` (a `pair` parameter in `ai/edits.py`), so `lasting_ops` keeps it and a replan re-cuts it (`_rejoin`). The pair alone lost the loop on 3 of the 5 rooms_seed rebuilds and 1 "flatter" (the new rooms put a room in its way, or joined the two already), so where it can't be cut the nearest other pair is, as "more loops" would; none fits: `edit_not_replayed` names why. A later `set_topology` to `linear` or `branching` lasts as a marker that drops the joins before it. Widened Owns by one line each in `ai/llm_edits.py` (the op description names the `pair` kind) and `tests/test_edit_interpreter.py` (`pair` among the schema's kinds).

## Follow-ups

1. A `rooms_seed` rebuild that re-cuts the loop on another pair says so only in the replay's note, which isn't surfaced: the version's warnings show `edit_not_replayed` only when no pair fits.
