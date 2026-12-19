# Tasks — S-458 Stock-sized dungeons (roadmap step 458)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-458-stock-size/<n>`. Task 1 raises the cap; 2 and 3 need it and own disjoint files. One look:
whether a stock-sized dungeon reads well, on the map and walking it.

## Tasks

- [x] 1. The cap is 60
  - Card: [cards/01-cap.md](cards/01-cap.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `ai/schema.py`, `ai/rule_planner.py` (the clamps), `ai/llm_planner.py`, `main.py` (`--rooms`), `web/index.html` (the room input's `max`), `web/src/main.ts` (the page's own clamp), the tests that assert the cap
- [x] 2. Quality bands past 30
  - Card: [cards/02-bands.md](cards/02-bands.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/quality.py` (the band rows), `scripts/quality_sweep.py` (room counts), `tests/test_quality.py`
- [x] 3. Stock-sized defaults
  - Card: [cards/03-defaults.md](cards/03-defaults.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `ai/rule_planner.py` (`_SIZE_ROOMS`), `web/index.html` (the room input's `value`), `web/src/main.ts` (its fallback), the tests that pin a planner's count by size
- [ ] 4. Look: a stock-sized dungeon reads well
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Size: S · Depends: 1, 2, 3
  - Waiting on the user: [458.1 to 458.3](../../../../acceptance/LOOKS.md#step-458-stock-sized-dungeons)
- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
