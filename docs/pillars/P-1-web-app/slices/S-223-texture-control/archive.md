# Archive — S-223 Texture control

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A Textures field (Default, Recipe, Library) and a `textures` link key pick a build's texture mode, kept by a reroll or an edit | `d5b00e62` |
| 2 | Acceptance: [step 223](../../../../acceptance/S-223-texture-control.md) | `dc3302af` |

## Decisions

1. **Texture control is step 223** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **`textures` rides at the request's top level, not in `controls`** (task 1). Like the stage seeds, it is saved in `request.json` as sent, so a rebuild (reroll) and every edit, built from `dict(saved)`, keep the parent's choice with no code of their own; a partial rebuild reuses the parent's DDS anyway. Values: `""`/left out (Default), `recipe` (Texture_Mode `procedural`), `library`; anything else a 400 (`server/app.py` `TEXTURE_CHOICES`). The page's link key is `textures`, a top key in `address.ts` (`TOP_FIELDS`), not a `FIELDS` entry: `FIELDS` lists `controls` keys, each of which must have a CLI flag (`tests/test_cli_controls.py`).
3. **The per-build choice is a context variable** (task 1): `generators/textures/factory.py` `texture_mode(mode)` sets it around the build in `_generate`; `get_provider` reads `EQ_S3D_TEXTURE_PROVIDER` first, then the build's choice, so the env override still wins. The build runs in the request's own thread, so the choice reaches every texture it draws and no other request's.
4. **Owns widened to `web/index.html`** (task 1): the Textures select (its own `group-textures` fieldset, every zone type) lives in the page's HTML, outside `web/src/`. Only that fieldset was added. Its id joins `tests/test_hygiene.py`'s allowed page controls (`_ALLOWED_WEB_INPUT_IDS`), as every new control's does.
5. **Controls mode only on the page** (task 1): the box sits in the Controls panel, which is off screen in Describe mode, so a described zone sends no `textures` (as the page sends no other off-screen control). The API takes it in either mode.

## Follow-ups

- **Textures in Describe mode.** The page sends `textures` only from the Controls; a box beside the description (or sending the Controls' value in both modes) would let a described zone pick it too. The API already takes it.
- **A `--textures` CLI flag.** `main.py generate` has no flag; the CLI still uses `EQ_S3D_TEXTURE_PROVIDER`. It would take the same three values and wrap the build in `texture_mode`.
- **The readout doesn't name the choice.** The panel shows no Textures row for the version on screen; the sidecar's Texture_Manifest has each material's mode, and `request.json` the choice.
