# Archive — S-112 Reroll and walls

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A reroll judges its room's floor alone first: at once after a show 3.1 to 0.75 s | `f4c69a09` |
| 2 | A wall Prop that cuts floor is moved along the wall first | `bb327c18` |
| 3 | Acceptance: [step 112](../../../../acceptance/S-112-reroll-walls.md) | `a1b94cf8` |

## Decisions

1. **Reroll and walls is step 112** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A reroll judges its room's floor alone first** (task 1, `f4c69a09`): `footprints.cuts_nothing_new` samples only
   the box the change touches (old and new models' cover, the mesh walls only their windows pick) and a 12 u ring, and
   shows the new Props cut nothing given the build's cut nothing: the ring joins through the box as before (at least
   as well with the models), and every free sample in the box joins a ring piece of at least `WALLED_OFF` not inside
   one plan. Else (False) the server waits for its floor warm (`_floor_wait`, the draw not counted) and the whole
   floor judges, so verdicts never change. `CutCheck`'s walk surface is `shell_report(floor_only=True)`.
3. **Widened past Owns: `analyzer/footprints.py`, `analyzer/traverse.py`** (task 1): the local check sits beside
   `check_room_props`, whose rules it mirrors; `floor_only` skips the room and corridor verdicts the cut check never
   reads (about 1 s).
4. **A wall Prop that cuts floor is tried at the next wall faces its line takes** (task 2, `bb327c18`):
   `placement._wall_moves` through `_put_wall` (other wall Props standing, spacing kept, a light at its own height,
   never its old spot), settled on the wall mesh (`_on_wall`) by `builder.moved_props`. Widened past Owns:
   `generators/decor/placement.py`, and `room_view.CutCheck` passes the build's wall mesh (in task 1's commit).

## Follow-ups

- **A reroll whose new Props do cut floor still waits for the whole floor** (2.9 s after the show for the pinned
  throne): moving a Prop needs the whole floor's verdict on each spot.
- **No wall Prop cut floor in 160 builds** (seeds 1-40 of dungeon, temple, city, outdoor dungeon): the wall move is
  checked only on a cut the test says; a stacked Prop or a Group's member that cuts floor still drops.
- **The local check's soundness was swept on one real cut**: 464 rerolls of 8 builds, 0 shown "cuts nothing" where the
  whole floor found a cut, but only 8 rerolls cut at all.
- **Not looked at in 3D or in the page**: the quick reroll and wall Props were checked through tests and the server only.
