# Archive — S-294 Sweep floor seams

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `floor_seams.seam_counts`/`format_counts`; the themed and connectivity sweeps print each build's seams by class and list any `off` one (`--no-seams` skips); dungeon, cave, warren seeds 1-5: door 24, cover 1, slope 0, off 0 | `08ae57e2`, `50c73cd4` |

## Decisions

1. **Sweep floor seams is step 294** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Two sweeps report the seams** (task 1, `08ae57e2`): `scripts/sweep_themed_navigability.py` (per build, CSV
   columns `seam_door`..`seam_off_at`, a per-key table, every `off` build listed) and `scripts/sweep_connectivity.py`
   (per cell, `--no-seams` skips). Report only: the gate verdict and exit code are unchanged. The mesh is built again
   from the built spec (the builder keeps only the TER): about 2 s (12 rooms) to 7 s (30 rooms) more per build.
3. **`--only dungeon` and `--pin-seeds`** (task 1): the themed sweep can name a no-theme dungeon and seeds 1..N, so it
   sweeps the builds a test names. Its `warren` is the warren archetype (theme), not step 284's `rule_set` warren.
4. **The connectivity sweep could not run** (task 1): its `_plan` passed `ZonePlan` a stale `theme=`; now `zone_type=`.

## Follow-ups

- `--outdoor` builds report no seams: their mesh is the outdoor backend's, not `build_mesh`'s, so `floor_seams` would
  judge a different mesh. Reporting them needs the backend's MeshBuilder.
- Not looked at in 3D: nothing new to see (report only; 0 `off` seams over the 15 builds).
