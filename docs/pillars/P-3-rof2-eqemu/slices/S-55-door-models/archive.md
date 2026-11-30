# Archive — S-55 Door models

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Door models is step 55** (the user, 2026-11-30: "continue on, let's aim to get as much done as possible"). Opened from open items whose files no step in flight owns.
2. **The door catalogue** (task 1): `rules/doors/catalogue.json` (`scripts/door_survey.py`) keeps the stock models
   stock swings (`opentype` 0) that are upright slabs hinged at their origin, in one frame: after `turn` (512 a circle)
   the latch is on `-y`, `width`/`height` at size 100, `thickness` the `x` interval. Themes come from
   `rules/doors/themes.toml` (classic reference zones per dungeon theme). 78 models, every theme has some.

## Follow-ups
