# Tasks — S-465 Props from asset packs (roadmap step 465)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-465-packs/<n>`.

## Tasks

- [x] 1. The pack format, its loader and its check
  - Card: [cards/01-pack.md](cards/01-pack.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `packs/`, `scripts/check_pack.py`, `rules/packs.toml`, `tests/test_packs.py`, `scripts/parts.toml`, `scripts/build_pages.py`, `mypy.ini`, `generators/pack_rules.py`, `rules/_templates/packs.toml`, `generators/rule_refs.py` (the family's line only), `scene/` and `exporters/gltf/` (the `METRES_PER_UNIT` constant only)

- [x] 2. The fixture pack
  - Card: [cards/02-fixture-pack.md](cards/02-fixture-pack.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `packs/`, `scripts/make_fixture_pack.py`, `scripts/check_pack.py`, the pack's own folder, `tests/test_packs.py`

- [x] 3. The door names and the EverQuest model leave the stock code
  - Card: [cards/03-moves.md](cards/03-moves.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/doors.py`, `generators/door_model.py`, `generators/sqlexport.py`, `exporters/eq/`, `generators/builder.py`, `scripts/parts.toml`

- [x] 4. Builds take Props from packs and doors from the generator
  - Card: [cards/04-switch.md](cards/04-switch.md)
  - Type: agent · Size: M · Depends: 2, 3
  - Owns: `generators/builder.py`, `generators/decor/`, `generators/doors.py`, `rules/decor/`, `server/app.py`, `web/src/`, `scripts/equiv.py`, `tests/`

- [x] 5. Delete the stock import
  - Card: [cards/05-delete.md](cards/05-delete.md)
  - Type: agent · Size: M · Depends: 4
  - Owns: `generators/decor/`, `generators/doors.py`, `rules/decor/`, `rules/doors/`, `server/app.py`, `web/src/`, `scripts/`, `tests/`, `docs/ARCHITECTURE.md`, `docs/GUIDE.md`

- [ ] 6. A fresh session checks the phase
  - Card: [cards/06-phase-check.md](cards/06-phase-check.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: this slice's `archive.md`

- [ ] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 6
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/acceptance/LOOKS.md, docs/pillars/, this slice
  - Where: MAIN checkout
