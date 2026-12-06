# Archive — S-277 Blend readout

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The page's plan readout gains a texture fold: one row per manifest texture with how it was drawn, a blend as its two textures (`textureReadout` in `web/src/api.ts`) | `87af50d8`, `d42671f7` |

## Decisions

1. **Blend readout is step 277** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The page lists the Texture_Manifest under a fold** (task 1): no texture list was on the page before, so `updatePanel` adds a `<details>` ("N materials, M of them blends") under the Textures row, one row per entry: the texture file's stem and its mode in the page's words; a blend reads "wild_plains to wild_dirt" with the mode it took. The rows come from `api.ts` `textureReadout` (pure, so node tests it); the test builds its own seed-7 wilderness through `shared_results` (no shared sidecar with blends existed).

## Follow-ups
