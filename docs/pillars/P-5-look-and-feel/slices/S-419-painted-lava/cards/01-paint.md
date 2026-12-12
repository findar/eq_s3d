# 1 — Paint lava

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-419-Req-1](../requirements.md#s-419-req-1), [S-419-Req-2](../requirements.md#s-419-req-2), [S-419-Req-3](../requirements.md#s-419-req-3). A `lava` painter in `painters/natural.py`, in the pack's liquid style (its water picture's web read as hot veins, 64 px repeat, drawn sharp); `recipes.PAINTED` maps `liquid_lava` (pool: more open melt) and `wild_lava` (ground: mostly crust) to it; `RecipeProvider` and the factory's `_has_recipe` send both to it in every mode but `placeholder`; the manifest names the family.

## Done when
- [x] `tests/test_lava_texture.py` (shape, wrap, detail, reads as lava, pool hotter than ground, colour follows base, modes, same bytes across processes, a `lava_forge` build's sidecar and `.eqg`); the library and conformance tests that pinned the placeholder now pin the painting.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- Lava stays out of `styles/texture_recipes.json` families, so the conformance bands (stone Look_Stats) don't grade it.
- No change to emissive lava (`core/eqg.py`) or the lava light.

## Result

Texture, archive and reroll tests (27 files) ✔ 627 passed, 10 skipped (the viewer tests need the frontend's packages). Quick tier not run on this machine (too slow here).
