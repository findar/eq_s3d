# Tasks — S-419 Painted lava (roadmap step 419)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-419-painted-lava/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Paint lava
  - Card: [cards/01-paint.md](cards/01-paint.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `generators/textures/painters/natural.py`, `generators/textures/recipes.py`, `generators/textures/procedural.py`, `generators/textures/factory.py`, `generators/textures/library.py` (comment), `generators/builder.py` (`texture_manifest`, `pixel_art`, `painted_flips`, the GLB's nearest list and frames), `core/eqg.py` (`_frame_textures`), `web/src/scene.ts` (`applyFrameFlips`, `clearDisposed`), `tests/test_lava_texture.py`, `tests/test_library_textures.py`, `tests/test_texture_conformance.py`, `tests/test_glb_textures.py`, `tests/test_frame_flip_view.py`

- [ ] 2. HUMAN: look
  - Card: [cards/02-look.md](cards/02-look.md)
  - Type: human · Depends: 1

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
