# Archive — S-298 Seam report cost

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The sweeps judge seams on the build's own TER (`BuildResult.ter_bytes`), not a second `build_mesh`: same seams (30 of 30), 2.5% faster; the real cost is `floor_seams._ground_cells` (filed) | `621486b0`, `8773d133` |

## Decisions

1. **Seam report cost is step 298** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The seam report judges the build's own TER** (task 1, `621486b0`): both sweeps parse `BuildResult.ter_bytes` (the
   bytes the walk gate reads; `vb.result.ter_bytes` under `--intrusion`) and hand it to `floor_seams`, which reads
   only materials, vertices and polygons. Same seams on 30/30 builds (dungeon, cave, warren, seeds 1-5, 12 and 30 rooms).
3. **The second mesh build was not the cost** (task 1): `build_mesh` is 0.19 s on a 30-room warren; `floor_seams`
   itself is 7.2 s, 5.9 s of it `_ground_cells`' per-face Python loop. Reuse saves 2.5% (3.19 s to 3.11 s per build).
   Owns kept to the sweeps: `analyzer/floor_seams.py` is step 297's.

## Follow-ups

- The seam report's real cost is `floor_seams._ground_cells`, a per-face Python loop (31k `np.cross` calls on a
  30-room build): vectorise it ([LESSONS](../../../../LESSONS.md#performance), "never reintroduce a per-cell Python
  loop"), outside this step's Owns while step 297 holds `analyzer/floor_seams.py`. P-5-161 stays open on it.
- `--outdoor` builds could now report seams too (the TER is the outdoor backend's own mesh), if `floor_seams`' room-box
  wall test suits an outdoor dungeon; not checked.
