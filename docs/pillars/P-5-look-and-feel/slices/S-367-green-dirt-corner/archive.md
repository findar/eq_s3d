# Archive — S-367 Green dirt corner

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A patch both grasses border fades into dry grass all round; a river bank runs mud, dirt, grass (`ground_fringe`, `_ground_fringe`, `FRINGES`): no hard edge between natural grounds at seeds 31337, 224 and 1-20 small but the road's mouth | `4c36a578`, `29dcf1f6` |
| 2 | Acceptance: [step 367](../../../../acceptance/S-367-green-dirt-corner.md) | `1e148434` |

## Decisions

1. **Green dirt corner is step 367** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **The corner was step 358's grass / dry grass seam, and its measure keyed seams by the corner alone** (task 1): at seed 31337 small the user's L notch is grid vertex (24, 12), where grass, dry grass and the wall's dirt band meet; the quads on both sides of the seam fade into the dirt, so it read as dirt against green grass. `_hard_pairs` now keys a hard edge by every texture its two quads show, and every seam step 358 left (36 at 31337 small) was dirt/dry/grass.
3. **A patch bordered by both grasses fades into dry grass all round** (task 1, `ground_fringe`, `_ground_fringe`): with one two-texture fade per triangle a three-ground meeting point always leaves a seam (Sperner's lemma, step 358 decision 3), so the three are kept from meeting: where the grass quads touching a patch of another family (dirt, mud, path, rock; corners count) hold both grasses, the grass ones are laid as dry grass (`ground_fringe`, in `_quad_materials`), and the grass corners of the fading quads touching it all show dry grass (`_ground_fringe`, in `_vertex_layers`, round `_two_layers`). Laying the dry grass on the quads, not only on the corners, keeps step 272's bar that a quad fades only towards a layer a gentle quad round the corner holds. Only the TER moves (31337 small, every other archive entry identical). Hard edges between natural grounds, 31337 small 36 -> 0, default 20 -> 0, 224 small 20 -> 0, default 16 -> 0, seeds 1-20 small 16-52 -> 0 each. Tried and dropped: the grass most of the border shows (the whole rim band took green, pulling every dry patch back from the dirt by a grid-stepped band of grass).
4. **The river bank (268.2) and the green squares (268.3) are the same class, the other way round** (task 1, coordinator's added cases): at seed 224 small with `N=zoneline,E=river` the bank is a strip of dirt and mud side by side, both touching the grass, so the dirt/mud line met the grass at a point. `ground_fringe` and `_ground_fringe` now run per family (`FRINGES`): the earths first, where a patch's border holds dirt and mud or the road, the patch's grass quads touching the mud or the road are laid as dirt (water, mud, dirt, grass up a bank; the mud and the road keep their quads; rock keeps its line); then the grasses as in decision 3. Hard edges, keyed by both quads: 224 small river 45 (30 green quads) -> 2 dirt/mud/path, default river 21 (18 green) -> 2; the 268.3 zone (31337 small) 36 green quads -> 0. On the TER, 224 small river 24 hard corners -> 1. Tried: mud giving way to dirt on the quads themselves (most of a one-quad bank's mud went).
5. **Widened Owns** (task 1): the wild and outdoor dungeon TER goldens, as step 358's decision 5.

## Follow-ups

- **Three earths still meet where the road, the dirt and the mud meet** (a river's mouth under the zone line: 2 hard edges at 224 small and default with `N=zoneline,E=river`, all brown, no grass). A fringe there would widen the road or give it a dirt shoulder along its whole length.
- Not looked at in 3D: the river bank's new dirt between the mud and the grass (224 small, river), and the dry grass fringe (31337 small); checked on top-down renders of the TER only.
