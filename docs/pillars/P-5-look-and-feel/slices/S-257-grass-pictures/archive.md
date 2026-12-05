# Archive — S-257 Grass pictures

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Under the library provider dry grass recolours the grass picture as it loads (`RECOLOURS["drygrass"]`: hue to straw, saturation 0.8, value 1.3): mean colour distance from grass 16.5 to 55.9 (seed-7 wilderness); no new art | `d3d3a80d`, `3fef00ad` |

## Decisions

1. **Grass pictures is step 257** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Dry grass is the grass PNG recoloured at load, no new art** (task 1). The pack has no dry grass; `RECOLOURS["drygrass"]` turns hue −0.25, saturation ×0.8, value ×1.3 before the tint. `pick` still names `floor_ground_grass`, so the sidecar's `library_png` stays a real file. Seed-7 wilderness: mean colour distance 55.9 (was 16.5).
3. **Owns widened by one line in `tests/test_texture_manifest.py`** (task 1): its byte comparison now passes `recolour_of(material)` to `library_rgb`. And by the `.eqg` goldens with a `wild_drygrass` material, recaptured: `tests/test_site_builds.py` STEP9 and STEP10 (all six), `tests/test_layout_engine.py` wilderness and outdoor_dungeon (with and without an install). Each moved by `wild_drygrass.dds` alone, and each old hash rebuilds with the recolour off.

## Follow-ups
