# Archive — S-278 Material kinds

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `library.kind` gives every surface a kind (built, natural, or none for open sky); `ground_blend` raises on a layer or path that isn't natural; today's pairs are all natural, no golden moved | `38d1e2bd` |
| 2 | Design from 13 stock `.s3d` dungeons: built never fades into natural (5417 u, all hard seams); with no cause the seam sits at a door or a slope break, with a cause stock paints it into whole covered tiles at the door (a ~29 u band, or a whole floor); ours: breach, ruin and collapse bands of a covered texture, hard seams elsewhere | `e40a367c`, `a822d3d3` |

## Decisions

1. **Material kinds is step 278** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Kinds are by material, not picture** (task 1, `38d1e2bd`): wilderness ground and liquids are natural by tail
   (`GROUND_KINDS`), so the rim stays natural though it borrows the masonry `wall_stone_depth`; a room surface takes its
   pack texture's kind (`NATURAL_STEMS`). `ground_blend` raises `ValueError` on any layer or path not natural.
3. **Task 2's Owns widened to a new `scripts/material_kind_survey.py`** (task 2, `e40a367c`): the design's measurements
   need a reproducible survey, as step 247's had; a new file, so no other task's Owns is touched.
4. **A cause draws covered tiles, never a blend** (task 2, `e40a367c`): stock paints dirt, moss, snow or breakage into
   the tile and lays it in whole tiles at the doorway (a band) or over a whole floor; a covered material is built kind.

## Follow-ups

- The rim (`wild_rim`) draws the pack's masonry picture `wall_stone_depth` for natural ground; a rock picture would
  match its kind.
- The covered texture: `covered(built, natural, cover, seed)` from two pack pictures through a seeded mask, named
  `<set>_floor_covered_<ground>`, built kind ([design](design.md), follow-up 1).
- Breach bands: a breach's host room's floor faces within one to two tiles of the door take the covered material
  (design follow-up 2).
- Ruin bands and abandoned floors: a `ruined` District's doors to natural ground take a broken band; an `abandoned` one
  beside a natural District may take the cover over its whole floor (design follow-up 3).
- Collapse patches: a `collapsed_gallery` in a built District takes a covered patch round its debris (design follow-up 4).
- A seam check: every built-to-natural floor seam in a build is on a door line or slope break, or on a covered material
  at a cause (design follow-up 5).
- A look (human): a breach band, a ruin band and a covered floor in the 3D viewer and client (design follow-up 6).
