# Archive — S-275 Notch copies

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_drop_unused` in `build_outdoor_ter`: an unused grid vertex takes over one of its copies, every other unused vertex is dropped and the faces renumbered; seeds 1-10 human and giant: unused vertices 65-119 to 0, reached faces unchanged | `4e7a8ba9`, `16e52a78` |

## Decisions

1. **Notch copies is step 275** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **No unused vertex, the grid kept in place** (task 1): `build_outdoor_ter` ends with `_drop_unused`. The host's grid prefix keeps its indices ((i, j), which `_grid_ids`, `welded` and the entrance tests read); a grid vertex no triangle uses (only fading quads touch it, each on its own copy: every seed has some, not just the notch's) takes over one of its copies' place, weight and triangles; then every other unused vertex goes and the faces are re-indexed. Seeds 1-10 human and giant: 65-119 unused before, 0 after; walk gate and format gate unchanged.

## Follow-ups

- **A plain wilderness TER still has unused grid vertices.** `build_wilderness_ter` (step 268) puts every fading quad on its own corner copies, so a grid vertex only fading quads touch is left with no triangle (11 on the outdoor dungeon host of human seed 1). The merged outdoor dungeon TER folds them (task 1); a wilderness zone ships them. The fix is the same fold in `generators/wilderness/build.py`, which S-274 owns now.
