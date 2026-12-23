# Archive — S-55 Door models

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Catalogue stock doors: Catalogue the stock door models | `67e835e7` |
| 2 | Doors pick a model that fits: Each door takes the stock model that fits its doorway | `a1de4a8c` |
| 3 | Acceptance section: Acceptance for door models | `39abfde8` |
| 4 | The look: dropped 2026-12-21: by the owner's decision D-6 (docs/REARCHITECTURE.md): the look judged stock door models, which builds no longer use since step 465 | — |

## Decisions

1. **Door models is step 55**. Opened from open items whose files no step in flight owns.
2. **The door catalogue** (task 1): `rules/doors/catalogue.json` (`scripts/door_survey.py`) keeps the stock models
   stock swings (`opentype` 0) that are upright slabs hinged at their origin, in one frame: after `turn` (512 a circle)
   the latch is on `-y`, `width`/`height` at size 100, `thickness` the `x` interval. Themes come from
   `rules/doors/themes.toml` (classic reference zones per dungeon theme). 78 models, every theme has some.

## Follow-ups
