# Tasks — S-466 Texture sheets from packs (roadmap step 466)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-466-texture-packs/<n>`.

Expected merges: 4, one for each of tasks 1 to 4 (tasks 3 and 4 may land as one if they finish together); at 8 the phase stops and reports. Tasks 3 and 4 can run side by side.

## Tasks

- [ ] 1. Sheets in the pack format, and the pack check learns slots
  - Card: [cards/01-sheets.md](cards/01-sheets.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `packs/`, `scripts/check_pack.py`, `rules/packs.toml`, `tests/test_packs.py`, `generators/textures/brief.py`, `tests/test_texture_sheet.py`, `scripts/parts.toml`

- [ ] 2. The pack provider
  - Card: [cards/02-provider.md](cards/02-provider.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/textures/factory.py`, `generators/textures/packed.py` (new), `generators/builder.py`, `scripts/parts.toml`, `tests/test_pack_textures.py` (new)

- [ ] 3. The Kenney library becomes the first pack
  - Card: [cards/03-library-pack.md](cards/03-library-pack.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/textures/library.py`, `generators/textures/factory.py`, `generators/textures/packed.py`, `generators/builder.py`, `generators/material_zone.py`, `generators/covered.py` (comments only), `assets/textures/kenney-retro-fantasy/` (its `pack.toml` and `SOURCE.md` only), `rules/packs.toml`, `scripts/texture_gallery.py`, `tests/test_library_textures.py`, `tests/test_covered_modes.py`, `tests/test_texture_manifest.py`

- [ ] 4. A replaced wall shows in both exports
  - Card: [cards/04-build-test.md](cards/04-build-test.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `tests/test_pack_sheet_build.py` (new)

- [ ] 5. A fresh session checks the phase
  - Card: [cards/05-phase-check.md](cards/05-phase-check.md)
  - Type: agent · Size: S · Depends: 3, 4
  - Owns: this slice's `archive.md`

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
