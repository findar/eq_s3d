# Archive — S-238 Texture record

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A build's answer, saved request, versions listing and readout name the mode the env override drew it with (`texture_override`), and `main.py generate` saves its request beside the sidecar | `521cc6c0`, `6c38b833` |

## Decisions

1. **Texture record is step 238** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **`texture_override` beside `textures`** (task 1): the answer, the saved request and the versions listing name the Texture_Mode `EQ_S3D_TEXTURE_PROVIDER` drew the build with (`""` when the choice drew it; a value naming no mode counts as unset, as the factory ignores it). It is read when the request is assembled and is not carried into a rebuild: each version names its own. The readout shows `Recipe (EQ_S3D_TEXTURE_PROVIDER; chose Library)`. Owns widened to `web/src/api.ts` (the two response types) and the versions listing in `server/app.py`.
3. **The CLI saves its request through the pipeline** (task 1): `main.py generate` passes `request=` to `generate_validated`, so `<name>.request.json` sits beside the sidecar as the server's does (`mode`, `source: "cli"`, `plan`, `textures` as the page names it, `texture_override` when set, plus the pipeline's seeds, `took_ms`, `created`).

## Follow-ups

- **The readout's override text is not seen in the browser.** Task 1 built the frontend but no one has opened a build made under `EQ_S3D_TEXTURE_PROVIDER` in the page to read its Textures row.
