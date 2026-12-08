# Archive — S-109 Props kept

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The room view's warms give way to a room being drawn: open at once after a show 0.60 to 0.29 s | `7d0eb597` |
| 2 | A Prop that cuts floor is moved (up to 3 spots) before it is dropped | `3f495e83` |
| 3 | Acceptance: [step 109](../../../../acceptance/S-109-props-kept.md) | `a297ec47` |

## Decisions

1. **Props kept is step 109** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The warm gives way to a draw, not the other way round** (task 1, `7d0eb597`): every `/api/room_decor` draw counts
   itself in flight (`server/app.py` `_drawing`); `_warm_build` reads the kept models one at a time and waits between
   them, and the floor warm's thread runs under a trace that waits at each Python call (not inside a module import).
   A guard of 2 s per run of draws (`WARM_YIELD_MAX`) keeps a draw that waits on something the paused warm holds from
   waiting for good. The trace costs the floor warm 7 to 10%.
3. **A Prop that cuts floor is tried at up to 3 other spots before it drops** (task 2, `3f495e83`):
   `placement.move_spots` (the spots its `at` gives, a POI's Dressing round its POI via `_dress_spots`, each taken only
   where `_floor_ok` takes it with the room's other Props standing), settled by `builder.moved_props`, judged by the
   gate's own test; kept at the first spot no cut names. Floor Props only, each moved once; the sidecar's decor block
   counts `moved`. The stream is keyed by the build's decor seed, the room and the Prop.
4. **Widened past Owns: `generators/decor/room_view.py`** (task 2): without it a room opened as built showed a moved Prop
   at the spot it was moved off, and a reroll with the build's seed dropped what the build moved. `built_moves` puts a
   moved Prop where the build kept it; `CutCheck` tries the build's moves before it drops. `tests/test_room_tools.py`
   keeps following the drop path (`MOVE_TRIES` 0 for its module); `tests/test_decor_cut_drop.py` checks the move.

## Follow-ups

- **A reroll sent at once after a build is shown still waits for the floor** (what's left of P-5-59): it needs the floor
  check the warm is making, 2.4 to 2.6 s after the open. Only a faster floor check would cover it.
- **Only a floor Prop on its own is moved**: a wall Prop, a stacked Prop or a Group's member that cuts floor still
  drops (none did in the 200 builds swept).
- **Cuts are rare**: seeds 1-40 of dungeon, cave, temple and city cut nothing before this step; of the outdoor dungeons
  only seed 2 (the pinned case) did.
- **Not looked at in 3D or in the page**: the moved throne and the quick open were checked through tests and the
  server only.
