# Archive — S-247 Texture transitions

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `scripts/texture_transition_survey.py` over 503 stock zones: Classic outdoors blend in painted two-surface tiles, Classic indoors cut hard on a door line, GoD on fades per vertex over one triangle (`Opaque_MPLBlend.fx`) and lays a coverage overlay; design.md picks per edge | `e8194e28`, `7d59e94e` |

## Decisions

1. **Texture transitions is step 247** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Blend on open ground, cut hard at thresholds indoors** (task 1, [design](design.md)). Stock open ground softens texture lines (classic painted tiles: named share 0.88 in classic outdoor zones; later per-vertex `MPLBlend` and `EQTZ` splat masks); stock dungeons and cities cut hard, at a doorway or wall to wall (classic dungeons: 0.87 of floor seam length in thresholds) and in corners (0.71-0.94 of upright wall seams). Ours would use a per-vertex blend (`a2b` material, weight 0/1 in u, tiling in the second UV) for wilderness ground, paths and a District's open edge, and a hard seam on the door line or at a corner for rooms, corridors and District gates. Vertex colour and decor at the line are not used (stock doesn't).

## Follow-ups

- **Write a blend material.** `core/ter.py` writes `.ter` version 3's two extra floats as 0 and the wilderness writes version 2; a blend needs version 3 with the tiling UV in those floats, the weight in u, and a material with `e_TextureDiffuse0/1` on `Opaque_MPLBlend.fx` (design "What it needs" 1).
- **Preview a blend.** The GLB and the web viewer draw one texture per material; a blend material needs two textures mixed by a vertex attribute (design 2).
- **Client check of a blend** (human): an exported zone with a blend material fades in the RoF2 client (design 3).
- **Jittered ground boundary** as the cheap fallback: break the per-quad staircase in `generators/wilderness/biome.py` `ground_materials` with value noise over a few quads (design, "Fallback").
- **Indoor seam placement audit**: check where room and corridor floor materials change today; put each change on the door line, and wall changes at a jamb or corner (design 4).
- **Coverage overlay**: 159 of 163 `.ter` v3 zones lay a zone-scale overlay over their tiling (`e_TextureCoverage0`); a look item to break the library textures' repeat (design 5).
