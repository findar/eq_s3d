# Archive — S-342 Look focus

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Focus links (`focus=`) frame one room, corridor, region or point and clip the rest | `e1ca57a1` |
| 2 | A feature gallery: one feature kind across many seeds of the real pipeline, one tile a seed | `7f044bad`, `dd1d089e` |
| 3 | Warmed look links open at once (`scripts/warm_looks.py`, `output/warm/`) | `dbbfd349` |
| 4 | Acceptance: [step 342](../../../../acceptance/S-342-look-focus.md) | `e5da9e20` |

## Decisions

1. **Look focus is step 342** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A focus hides the rest with a clip box** (task 1): the GLB is one terrain mesh with no per-room nodes, so every drawn material is clipped to the focused thing's box (a room's outline bounds, 80 under its floor to 260 over it, cut at rooms stacked over or under it). Owns widened to `web/src/controls.ts` (`setStart` takes a start pitch).
3. **The warm key is what decides the build** (task 3): the resolved plan (a blank decor counted as the default), the Rim, trees and Sites, the pinned and stage seeds, the Textures choice and override, and the running source's fingerprint. Only a new zone with a pinned seed takes part; warm answers live in `output/warm/`. The gallery builds through the same path, so its tile links open warm too.

4. **A gallery gives one tile a seed by default** (task 2, `--per-seed`): the first fissure gallery took all 12 tiles from 5 seeds.

## Follow-ups

- The warm has to be run again after every server restart on new code (the key holds the source fingerprint); nothing runs it for the lead yet, and `output/warm/` is never pruned past entries whose builds are deleted.
- One waiting look link cannot be warmed: [S-45](../../../../acceptance/S-45-map-labels.md)'s 24-room corrupted_sanctum, sunken_ruin, tomb intrusion at seed 2002 answers 503 (its pinned seed fails the gate today), so the page fails it too.
- Gallery tiles are plain cut-outs: no preview water, no ground blend's second texture, the lava's glow as trimesh writes it back. A tile's link shows the real look.
- A room focus starts the camera south of the room's middle; in an L or ring room that spot can fall in a wall (not seen on the seeds checked).
