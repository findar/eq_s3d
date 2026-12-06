# Archive — S-293 Rebuild keeps edits

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Measured: a `rooms_seed` rebuild already replays a version's edits (step 50, `rebuild.replay`) and a `decor_seed` one builds from the saved spec; the `decor_seed` case pinned by a test | `f59639e0`, `b8a82ee1` |

## Decisions

1. **Rebuild keeps edits is step 293** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **P-6-2 was already fixed by step 50; task 1 adds the decor_seed case** (task 1). `server/app.py` `_generate` replays a version's `edits` (`generators.rebuild.replay`) on a `rooms_seed` replan, and a `decor_seed` rebuild builds from the saved spec, which has them. `tests/test_edits_rebuild.py` covered `rooms_seed` (step 50, re-verified in step 73 decision 3); it now also rebuilds the edited version at a new `decor_seed`. No code change. P-6-2 still reads open in the pillar and root `OPEN.md`: the close marks it fixed.

## Follow-ups
