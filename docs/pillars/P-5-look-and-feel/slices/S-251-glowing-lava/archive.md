# Archive — S-251 Glowing lava

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `write_glb` gives every lava material (`liquid_lava`, `*_lava*`) its own texture as an emissive at full strength, so the preview draws it lit; the `.eqg` unchanged | `fb662a1b`, `20c28715` |

## Decisions

1. **Glowing lava is step 251** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Lava glows by a GLB JSON patch** (task 1, `core/eqg.py` `_emissive_lava`): a material named `liquid_lava` or containing `_lava` (so `wild_lava` too) takes its own base-colour texture as `emissiveTexture` (same texture index, so a `library` sampler carries over) at `emissiveFactor` [1, 1, 1]. A GLB with no textured lava is byte-identical; the `.eqg` is untouched.

## Follow-ups

- **A lava light in the preview?** The lava draws lit but casts no light on the pit walls; a warm point light per pool in the viewer (or the sidecar's lights) would sell the glow. `web/src/scene.ts` needed no change for the emissive itself; not yet looked at in the browser.
