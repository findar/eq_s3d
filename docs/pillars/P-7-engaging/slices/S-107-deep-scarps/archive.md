# Archive — S-107 Deep scarps

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A scarp host's long plan is laid out again moved across the approach (`_wide_moves`, at most 3) before refusal; refused 1 to 0 of 1716, only giant 5 seed 21 changed (a 362.8 u cliff opening, passes the gate) | `b16b9675` |
| 1 | Before a scarp host's plan is refused, its long plans are laid out again moved across the approach; refused 1 to 0 of 1711 (giant 5 seed 21, 363 u cliff opening), 1715 of 1716 jobs identical | `b16b9675` |

## Decisions

1. **Deep scarps is step 107** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Giant 5 seed 21 was held by reach, not depth** (task 1): at -150 u a cliff opening's climb to the foot needs
   298 u of run, under the 380 u bar. The face stands 280 u past the footprint's edge; room_3, across the centre
   line and 72 u nearer the way in than the entrance room, held the move toward the flank 16 u short. So the fix
   fits the layout across rather than lifting it: before a scarp host's plan is refused, each long full plan is laid
   out again moved across the approach, either way (`_wide_moves`, `WIDE_TRIES` 3). Only plans that were refused can
   change: of step 94's 1716 jobs, refused 1 to 0, giant 5 seed 21 now a 363 u cliff opening (gate passed), 1715
   identical; no golden or fixture moves.

## Follow-ups

- **The refusal path has no pinned case now** (task 1): `plan_dungeon` still raises `EntranceError` when no plan,
  moved across too, is within the bar, but none of step 94's plans reaches it.
- Not looked at in 3D or the client: giant 5 seed 21's new cliff opening (layout moved 175 u across the approach).
