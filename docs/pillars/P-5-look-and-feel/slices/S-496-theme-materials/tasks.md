# Tasks — S-496 Four themes get their own stone (roadmap step 496)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-496-theme-materials/<n>`.

Task 3 is four `Behaviour:` commits, one a theme, each with the corpus re-recorded.

Expected merges into master: 2: the candidates, then the four themes.

## Tasks

- [ ] 1. Five candidates a theme
  - Card: [cards/01-candidates.md](cards/01-candidates.md)
  - Type: agent · Size: M · Depends: S-498/1, S-493/1, S-501/1
  - Owns: this slice's `candidates/` (new)

- [ ] 2. Pick one a theme
  - Card: [cards/02-pick.md](cards/02-pick.md)
  - Type: human · Size: S · Depends: 1

- [ ] 3. The picks go in
  - Card: [cards/03-picks.md](cards/03-picks.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `rules/themes/mine_delve.toml`, `rules/themes/warren.toml`, `rules/themes/war_city.toml`, `rules/themes/corrupted_sanctum.toml`, `styles/texture_sheet.json`, `tests/test_theme_files.py`, `tests/test_district_purposes.py`, `docs/acceptance/LOOKS.md` (the rooms an open look names); the corpus, goldens and pins of those four themes, re-recorded

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
