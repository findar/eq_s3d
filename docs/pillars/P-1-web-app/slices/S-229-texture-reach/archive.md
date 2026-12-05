# Archive — S-229 Texture reach

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Textures from Describe mode (a box mirroring the Controls'), `main.py generate --textures default/recipe/library` (the env override still wins), and a readout Textures row for the version on screen (the generate answer and versions listing name the choice) | `95cc8791` |

## Decisions

1. **Texture reach is step 229** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **One Textures choice, two boxes** (task 1): Describe mode's box (`describe-textures`, beside the description in the bar) mirrors the Controls' `textures`: `syncControls` copies the Controls' value into it, and a change to it sets the Controls' one. So the link's `textures` key, a switch of mode and the address all keep one choice, and the Describe link carries `textures=` too (`address.ts` `rebuildQuery`).
3. **The server names the choice; Owns widened to `server/app.py`** (task 1): the page can't read `request.json` (the build-file route doesn't serve it), so the generate answer (`GenerateResponse.textures`, from the request, so a rebuild names its parent's) and the versions listing (from each version's `request.json`; `""` for one saved without it) carry it. The readout's Textures row is built in `main.ts` (`m-plan-extra`), not in `index.html`. It names the choice, not what drew it: under `EQ_S3D_TEXTURE_PROVIDER` the row still says the choice.
4. **`--textures default|recipe|library`** (task 1): the page's values with Default named; `main.py` maps them to the Texture_Mode (`TEXTURE_FLAG_MODES`) and wraps the build in `texture_mode`, so the env override still wins.

## Follow-ups

- **The readout names the choice, not what drew it.** Under `EQ_S3D_TEXTURE_PROVIDER` the Textures row still shows the request's choice; the sidecar's Texture_Manifest has what drew each material.
- **A CLI build saves no request.** `main.py generate --textures` records the choice only in the sidecar's Texture_Manifest (each material's mode), not as a choice the way the server's `request.json` does.
