# Archive — S-326 Zone walls build

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The walk gate stops at a wall standing on uncut ground (reach unchanged over step 83's 120 builds) | `f4c9b50f` |
| 2 | A wilderness's invisible shell: a `vista` edge, side walls, lid and floor in one hidden material, the ground running on as scenery (play share 88.7-90.1%), a zone line's box a gate across its wall | `910d56a6` |
| 3 | Maps outline the play area inside the walls, each zone line drawn on its wall; the sidecar's walls as polylines | `b111916b` |
| 4 | Acceptance: [step 326](../../../../acceptance/S-326-zone-walls-build.md) | `c38736cd` |

## Decisions

1. **Zone walls build is step 326** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The walk gate cuts a weld only where a wall stands free of the floor** (task 1): a solid steep face that shares no vertex with any standable face runs step 83's through-wall test on the welded joins near it. A wall welded to its floor (a room's own wall) stays with the seam rule, so dungeon reach is unchanged (120 of 120 step 83 builds).
3. **The shell stands on the ground's grid lines** (task 2): each wall runs straight along a fine vertex line, floor to lid, on its own vertices; the ground runs on under it uncut. A river's wall stands on the water's edge (one matrix cell in), a vista's on its scenery band's inner line, a zone line's one fine cell inside its gap ring.
4. **The vista band is inside the footprint** (task 2): up to 4 matrix cells (640 u; `matrix.VISTA_CELLS`) of the side become scenic plains past the wall, not added terrain, so the zone's drawn size is unchanged.
5. **A zone line's road runs 120 u past its wall, not the design's 200 u or more** (task 2): the wall stands one fine cell inside the one-cell gap ring. The `ATP` gate spans the gap, from 50 u in front of the wall to 80 u past it (130 u), 300 u tall.
6. **The lid and floor are always built with the walls, both wound down** (task 2): lid 770 u over the highest play ground, floor 200 u under the lowest ground less the water depth; the material is one constant (`library.HIDDEN_MATERIAL`, `Boundary.fx` over a clear texture) for the client check to swap.
7. **Task 2 widened its Owns** to `generators/wilderness/rewrite.py` (a vista rim is sealed by its wall), `core/eqg.py` (the hidden material is left out of the GLB preview), `generators/builder.py` (packs the clear texture; task 3's file) and `tests/test_wilderness_biome_kit.py`.

8. **A zone line is drawn on the maps at its wall** (task 3): the sidecar's `zoneline` wall cut to its gate's span, as a line and a `Zone line` label on the EQ map and a line on the SVG (`eqmap.zoneline_marks`, carried in `SiteMarks.zonelines`, so the pipeline needed no change). The outline needed no change: the flood stops at the walls.
9. **Task 4 widened its Owns** to `web/index.html` and `web/src/api.ts`: each edge control offers `vista`, so the acceptance links can build one.

## Follow-ups

- The 3D view can't show the hidden shell (it is left out of the GLB); a toggle that draws it would let a look check where the walls stand.
- A zone line's road runs on 120 u past its wall; the S-324 design asks for 200 u or more (a wider gap ring, or the wall further in).
- The walls must stand on the ground's grid lines (the walk gate parts welds only along an edge the wall crosses); a wall at any angle needs the ground cut, or the weld test run per crossing.
- The zone line's EQEmu `zone_points` row (where it sends the player) is still not written.
- A fence up a climbable slope (design item 4, Butcherblock) is not built.
- The planner never picks a `vista` edge; only the edge controls do. The server's edge error still lists only mountain, river or zoneline (`server/app.py`).
- The client check (task 5) decides `Boundary.fx` or `Alpha` for `library.HIDDEN_SHADER`, and whether the lid and floor are needed.
