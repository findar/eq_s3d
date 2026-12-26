# Tasks — S-503 The picked lava, dark water and slime (roadmap step 503)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-503-picked-liquids/<n>`.

Task 1 changes no build. Task 2 is a `Behaviour:` change, the corpus re-recorded where a zone has one of the three.
Task 1 goes in before [step 502](../S-502-doorways-and-halls/tasks.md)'s tasks 3 to 5, which edit two of its files.

Expected merges into master: 2.

## Tasks

- [x] 1. A pack names one liquid, and says how large it is
  - Card: [cards/01-name-and-size.md](cards/01-name-and-size.md)
  - Type: agent · Size: M · Depends: S-501/1
  - Owns: `generators/builder.py` (`assign_texel_densities`, `painted_flips`, `paint_name`, `texture_manifest`, `_draw_textures`, and what is new), `generators/liquid_looks.py`, `generators/textures/brief.py` (`collect` and what is new), `generators/pack_baseline.py`, `packs/sheets.py`, `packs/__init__.py` (its words), `scripts/check_pack.py` (`sheet_faults`), `styles/texture_sheet.json` (the liquid slot), docs/BRIEF_FORMAT.md, `tests/test_pack_liquids.py` (new), `tests/test_packs.py`, `tests/test_pack_textures.py`

- [x] 2. The three liquids in the pack
  - Card: [cards/02-pack.md](cards/02-pack.md)
  - Type: agent · Size: M · Depends: 1, S-500/14
  - Owns: `packs/painted_all/`, `tests/test_pack_liquids.py`; the corpus and pins, re-recorded
  - Where: the art pipeline's session, on a branch the lead makes

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
