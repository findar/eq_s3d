# Archive — S-224 Sharp pixels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The preview GLB gives every `library` material's texture a nearest-magnification sampler, so pack pixel art stays crisp up close; a `library` entry of the Texture_Manifest names its pack PNG (`library_png`) | `0b5d7b0b` |
| 2 | Acceptance: step 224's look (the section left the look list on 2026-12-23) | `71b59e82` |
| 3 | The look, 224.1, was dropped on 2026-12-23 and not looked at: decision 5 | — |

## Decisions

1. **Sharp pixels is step 224**. Opened from open items whose files no step in flight owns.
2. **The sampler lives in the GLB** (task 1, `core/eqg.py`). trimesh writes no glTF samplers, so `write_glb(nearest=...)` patches the exported GLB's JSON: each named material's base-colour texture points at `NEAREST_SAMPLER` (mag NEAREST, min LINEAR_MIPMAP_LINEAR, wrap REPEAT); a texture shared with an unnamed material is copied first. Every other texture keeps no sampler (the glTF default), so a GLB without library materials is byte-identical. three.js's GLTFLoader honours it; `web/src/scene.ts` doesn't override filters (comment only).
3. **Nearest follows the Texture_Mode, not the name** (task 1). The builder passes every material whose mode is `library`: `wild_*` ground and `liquid_water` by default, every room surface with a pick under `EQ_S3D_TEXTURE_PROVIDER=library`. Owns widened by one keyword on the builder's `write_glb` call to hand those names over.
4. **The manifest's `library_png`** (task 1) is the pack PNG's path from the repo root (`assets/textures/kenney-retro-fantasy/<stem>.png`), on `library` entries only.
5. **The look is dropped, not passed** (task 3, 2026-12-23). 224.1 judged the Kenney pixel-art ground up close and far away. That pack is leaving entirely, so the look is superseded: there will be no pixel-art ground to judge. The sampler and the manifest field are unchanged by this.

## Follow-ups

- **Nearest for the recipe and placeholder textures?** Only `library` textures are pixel art; recipes and labelled placeholders keep linear magnification. If the look prefers one crisp style everywhere, it's one argument at the builder's `write_glb` call ([P-5-89](../../OPEN.md#p-5-89)).
