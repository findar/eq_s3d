# Archive — S-224 Sharp pixels

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Sharp pixels is step 224** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The sampler lives in the GLB** (task 1, `core/eqg.py`). trimesh writes no glTF samplers, so `write_glb(nearest=...)` patches the exported GLB's JSON: each named material's base-colour texture points at `NEAREST_SAMPLER` (mag NEAREST, min LINEAR_MIPMAP_LINEAR, wrap REPEAT); a texture shared with an unnamed material is copied first. Every other texture keeps no sampler (the glTF default), so a GLB without library materials is byte-identical. three.js's GLTFLoader honours it; `web/src/scene.ts` doesn't override filters (comment only).
3. **Nearest follows the Texture_Mode, not the name** (task 1). The builder passes every material whose mode is `library`: `wild_*` ground and `liquid_water` by default, every room surface with a pick under `EQ_S3D_TEXTURE_PROVIDER=library`. Owns widened by one keyword on the builder's `write_glb` call to hand those names over.
4. **The manifest's `library_png`** (task 1) is the pack PNG's path from the repo root (`assets/textures/kenney-retro-fantasy/<stem>.png`), on `library` entries only.

## Follow-ups

- **Nearest for the recipe and placeholder textures?** Only `library` textures are pixel art; recipes and labelled placeholders keep linear magnification. If the look prefers one crisp style everywhere, it's one argument at the builder's `write_glb` call.
