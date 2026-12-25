# Tasks — S-497 Boulders and corner trims, from a pick (roadmap step 497)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-497-picked-shapes/<n>`.

Tasks 1 and 4 draw candidates and land no code. Tasks 3 and 6 are `Behaviour:` changes, the corpus re-recorded. The two shapes don't wait for each other.

Expected merges into master: 2, one a shape.

## Tasks

- [ ] 1. Five boulders to pick from
  - Card: [cards/01-boulders.md](cards/01-boulders.md)
  - Type: agent · Size: S · Depends: S-498/1
  - Owns: this slice's `candidates/` (new)

- [ ] 2. Pick a boulder
  - Card: [cards/02-pick-boulder.md](cards/02-pick-boulder.md)
  - Type: human · Size: S · Depends: 1

- [ ] 3. The picked boulder
  - Card: [cards/03-boulder.md](cards/03-boulder.md)
  - Type: agent · Size: M · Depends: 2, S-498/3
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/boulder.py` (new), `generators/shapes/tops.py`, `generators/mesh/features.py`, `generators/room_features.py`, `scripts/parts.toml`, `tests/test_boulders.py` (new), `tests/test_geometry_feature_tops.py`; the corpus and pins, re-recorded

- [ ] 4. Five corner trims to pick from
  - Card: [cards/04-trims.md](cards/04-trims.md)
  - Type: agent · Size: S · Depends: S-498/1
  - Owns: this slice's `candidates/`

- [ ] 5. Pick a trim
  - Card: [cards/05-pick-trim.md](cards/05-pick-trim.md)
  - Type: human · Size: S · Depends: 4

- [ ] 6. The picked trim
  - Card: [cards/06-trim.md](cards/06-trim.md)
  - Type: agent · Size: M · Depends: 5, S-494/4
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/rooms.py`, `styles/texture_sheet.json`, `tests/test_wall_bands.py`; the corpus and pins, re-recorded

- [ ] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
