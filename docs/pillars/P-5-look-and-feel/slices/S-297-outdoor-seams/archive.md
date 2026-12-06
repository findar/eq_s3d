# Archive — S-297 Outdoor seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `floor_seams.seam_mesh` builds the outdoor backend's TER, `doorways` adds the Tunnel's door and the Mouth's opening, the host blend reads as natural ground, far natural faces skipped (19 s to 0.9 s a build); outdoor seeds 1-5: one `door` seam each, off 0; the outdoor sweep reports seams (lead) | `0576758e`, `d38eb7fc`, `59da0498` |

## Decisions

1. **Outdoor seams is step 297** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An outdoor dungeon is judged on the TER it ships** (task 1, `0576758e`): `floor_seams.seam_mesh(spec)` returns the
   outdoor backend's merged TER (`build_outdoor_dungeon_ter`) for an outdoor dungeon, `build_mesh` otherwise;
   `floor_seams` reads a `MeshBuilder` or a `TerFile` alike. `build_mesh` of an outdoor spec has no Tunnel or Mouth (0 seams).
3. **The Mouth is a doorway** (task 1): `floor_seams.doorways(spec)` adds the Tunnel's door into its room and the Mouth's
   opening at the portal. Every outdoor build's one seam is the Tunnel's laid floor meeting the Mouth's `wild_dirt` there,
   so it is `door` (seed 1 read `off` before).
4. **A host blend reads natural** (task 1): `ground_kinds` reads `<low>2<high>` (both natural) as natural, so a fade between
   grounds is never a seam but a blend face meeting a laid floor would be one (it was skipped before).
5. **Far natural faces are left out before rastering** (task 1): exact (same seams with and without), and an outdoor
   build's seam check drops from about 19 s to 0.9 s.

## Follow-ups

- The sweeps still build `build_mesh(spec)` for seams and skip `--outdoor` builds: `scripts/sweep_themed_navigability.py`
  `_seams` should call `floor_seams.seam_mesh(spec)` and `_build_outdoor` report its seams (step 298 owned the sweep
  scripts while this ran).
- Not looked at in 3D: the Mouth seams (seed 1, portal near (540, 10, 0)).
