# Tasks — S-500 Covers, frames, peaks and colours that don't fit (roadmap step 500)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-500-misfits/<n>`.

Tasks 1, 2 and 3 are small and share one branch: three `Behaviour:` commits, each with the corpus re-recorded, and one quick tier at the end. Task 6 is `Behaviour:` too.

Task 9 goes on step 501's branch, right after its task 1.

Expected merges into master: 5: tasks 1 to 3; the sheets; the colours; and two from the art pipeline, the rock (task 10) and the picked colours (task 7).

## Tasks

- [ ] 1. A collapsed gallery keeps a clean floor
  - Card: [cards/01-covers.md](cards/01-covers.md)
  - Type: agent · Size: S · Depends: S-493/5
  - Owns: `generators/covered.py`, `tests/test_covered_floors.py`; the corpus and pins, re-recorded

- [ ] 2. A frame stands at the room that wants the door
  - Card: [cards/02-frame-end.md](cards/02-frame-end.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/transitions.py` (`draw_transition` only), `tests/test_transition_rules.py`; the corpus, goldens and pins, re-recorded

- [ ] 3. No lone peak in a rock floor or roof
  - Card: [cards/03-peak.md](cards/03-peak.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/outline.py` (`add_relief`, one new function and two constants), `tests/test_relief.py`; the corpus and pins, re-recorded

- [ ] 4. Four sheets of five colours
  - Card: [cards/04-sheets.md](cards/04-sheets.md)
  - Type: agent · Size: M · Depends: S-493/5
  - Owns: this slice's `candidates/` (new)

- [ ] 5. Pick the colours
  - Card: [cards/05-pick.md](cards/05-pick.md)
  - Type: human · Size: S · Depends: 4

- [ ] 6. The picked colours go in
  - Card: [cards/06-colours.md](cards/06-colours.md)
  - Type: agent · Size: M · Depends: 5, S-501/1
  - Owns: `rules/themes/temple.toml`, `rules/themes/sunken_ruin.toml`, `rules/themes/ice_keep.toml`, `rules/doors/themes.toml`, `styles/texture_recipes.json`, `generators/transitions.py` (`doorway_material` only), `packs/painted_all/` (stale pictures out), `tests/test_theme_colours.py` (new), `tests/test_texture_conformance.py`, `tests/test_transition_rules.py`; the corpus and pins, re-recorded

- [ ] 7. The picked colours, painted
  - Card: [cards/07-pictures.md](cards/07-pictures.md)
  - Type: agent · Size: S · Depends: 6, 10
  - Owns: `packs/painted_all/`
  - Where: the art pipeline's session; the lead merges

- [ ] 9. Set stones no longer stand for rock
  - Card: [cards/09-own-rock.md](cards/09-own-rock.md)
  - Type: agent · Size: S · Depends: S-501/1
  - Waits: the owner's four rock picks. If they come first, task 10 replaces the pictures and this task is dropped
  - Owns: `packs/painted_all/`, `tests/test_pack_ledger.py`, `tests/test_pack_textures.py`; the corpus and pins, re-recorded

- [ ] 10. Rock without a mark, and joints without blue
  - Card: [cards/10-rock.md](cards/10-rock.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `packs/painted_all/`, `tests/test_pack_textures.py`
  - Where: the art pipeline's session, which can paint before task 9 is in; the lead merges

- [ ] 8. Close
  - Card: [cards/08-close.md](cards/08-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 7, 9, 10
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
