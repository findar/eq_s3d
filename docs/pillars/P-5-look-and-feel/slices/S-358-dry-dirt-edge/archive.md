# Archive — S-358 Dry dirt edge

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Dirt fades into dry grass: a quad's corners show no three layers where that can be helped (`_two_layers`); the wall's dirt band wanders (`EDGE_WANDER`) | `fee97936`, `12276c1b` |
| 2 | Acceptance: [step 358](../../../../acceptance/S-358-dry-dirt-edge.md) | `436d0b3a`, `1ed75c96` |

## Decisions

1. **Dry dirt edge is step 358** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A quad's corners never show three layers it can't fade between, where that can be helped** (task 1, `_two_layers`, `_layer_families`): the hard squares were quads whose corners showed three layers (grass and dry grass meeting the wall's dirt band, a one-quad strip of grass between dirt and dry grass); a two-texture blend showed the third as the wrong one. One or two corners move to a layer a quad round them holds when that lowers the three-layer quads; one still showing three fades between the two that leave the third to its own family (grasses; dirt, mud, path; rocks). A quad whose own layer shows at no corner fades between its corners' two and is laid as the one it fades from (`settle_blend`).
3. **Zero hard edges between natural grounds can't be reached with one two-texture fade per triangle** (task 1): wherever the grass / dry grass line runs into the dirt, some triangle has all three at its corners (Sperner's lemma). What's left is dry/grass only: hard edges by pair, master with step 352 -> after, 31337 small 51 -> 36, default 107 -> 80, 224 small 40 -> 20, default 87 -> 60 (no dirt or cliff pair left). Step 352 (merged first) had taken 65 -> 51, 121 -> 107, 60 -> 40, 106 -> 87.
4. **The wall's dirt band wanders** (task 1, `FOOT_WARP_SALTS`): past `FOOT_REACH[0]` a quad reads its wall distance from a quad up to `EDGE_WANDER` away, so the band's outer line leaves the grid.
5. **Widened Owns** (task 1): the wild and outdoor dungeon TER goldens (`tests/test_layout_engine.py`, `tests/test_site_builds.py`, `tests/test_material_names.py`), as step 345's decision 5; step 352's three-layer bar in `test_every_ground_meeting_fades` also accepts a seam on a quad whose corners show three layers.

## Follow-ups

- **A grass / dry grass seam is left where both meet the dirt.** Only a blend of three textures (stock's coverage-map `MPLBlend`, unchecked in the client) would take it; until then the seam is the least-contrast one.
- **The dirt band at a wall's foot is still narrow (1 to about 3 quads).** If the look still reads as a stripe, widen `FOOT_REACH` (a step 321 call).
