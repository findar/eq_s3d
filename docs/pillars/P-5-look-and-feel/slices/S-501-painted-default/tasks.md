# Tasks — S-501 Painted pictures by default (roadmap step 501)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-501-painted-default/<n>`.

Task 1 is a `Behaviour:` change that moves nearly every dungeon in the corpus. It goes in right after steps 489 and 493 have landed theirs, and before [step 496](../S-496-theme-materials/tasks.md), whose new stone would otherwise be drawn with stock pictures.

Expected merges into master: 1, both tasks on one branch.

## Tasks

- [x] 1. What a build draws with no setting
  - Card: [cards/01-default.md](cards/01-default.md)
  - Type: agent · Size: M · Depends: S-493/5, S-489/2
  - Owns: `generators/builder.py` (`pack_folders`, `offered_packs`, `asked_pack`, `pack_sheets` and their constants), `generators/textures/factory.py`, `generators/textures/packed.py`, `generators/textures/recipes.py` (`resolve` only), `tests/test_pack_setting.py`, `tests/test_texture_recipes.py`, `tests/test_pack_textures.py`, `tests/test_library_textures.py`, `tests/test_texture_control.py`, and any other test whose pin holds a default dungeon's picture; the corpus, goldens and pins, re-recorded

- [x] 2. The words, the page and the installed copy
  - Card: [cards/02-words.md](cards/02-words.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `web/index.html`, `web/src/`, `server/app.py`, `main.py`, `generators/pack_baseline.py`, `scripts/blind_look.py` (the `--pack` default), `scripts/pages_smoke.py`, `scripts/build_pages.py` (`write_licence_page` only), `server/licence_page.py` (new), `scripts/parts.toml`, `tests/test_pages_bundle.py`, `packs/painted_all/SOURCE.md` (the line on what reads it), `docs/GUIDE.md`, `docs/ARCHITECTURE.md`, `README.md` (the sentence on pictures), `tests/test_pack_request.py`, `tests/test_pack_baseline.py`, `tests/test_pack_control.py`

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
