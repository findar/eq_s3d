# Archive — S-317 Floor variety

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Library floors vary per tile (wear, stain, size and colour jitter) seeded by the material's name: repeat score 1.0 to 0.33-0.55, still tiling | `91074799`, `3c34a6b4` |
| 2 | Acceptance: [step 317](../../../../acceptance/S-317-floor-variety.md) | `67b14e47` |

## Decisions

1. **Floor variety is step 317** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The repeat is broken in the library path; recipe painters stay as they were** (task 1). The default floors repeat their 64-pixel pack tile 4x4 inside each texture (repeat score 1.0); the recipe painters already draw every slab across the whole texture (0.016 to 0.028). Stock does the same: each 256-pixel floor bitmap draws each tile by hand.
3. **The variety is seeded by the floor material's name** (task 1), not the build's: the builder's texture seed mixes the build with each material's own name, so a floor and its covered rows would otherwise vary differently and stop matching tile for tile. Per-build change is follow-up 1.
4. **Repeat score** (task 1, `variety.repeat_score`): autocorrelation peak of the detail (luminance less a sigma-2 wrapped blur) at lags past 8 px, joints left out; stock classic floors median 0.10, 75th percentile 0.23. The covered-floor seam check (`tests/test_library_textures.py`) now measures the edge against the biggest inside row step, since the patchwork ground is smoother inside than the tiled one.
5. **Byte goldens recaptured outside Owns** (task 1): `tests/test_layout_engine.py` (5 room-graph goldens and both with-install), `tests/test_walls_mixed.py` (3), `tests/test_site_builds.py` (od STEP9 and STEP10). Each build checked: with `library.varied_rgb` drawing the plain picture it is the old hash, and only the room floor's `.dds` entry differs.

## Follow-ups

1. Vary floors per build: the builder (`generators/builder.py`) passes one seed shared by a floor and its covered rows, mixed into `floor_rgb`'s name seed.
2. A larger repeat: the same 256-pixel picture still comes round every 28 u. Stock ships two to four variants of a floor (qeynos `wafl1`-`wafl3`, kaesora `kaeflor0`-`kaeflor2`); per-room variant materials or a per-room UV offset or turn (`generators/geometry.py`), or 512-pixel floors.
3. Walls, ceilings and wilderness ground still repeat their 64-pixel pack tile.
