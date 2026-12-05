# Archive — S-233 Railed stock

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Stock's railed wells measured (`well_drop_survey.py`'s rail reading): highkeep rails 82-100 % of its edge, its 2-6 u drops too, and riftseekers' open and railed edges share one 1.8 u drop, so a railed well stays whole; no geometry change | `b1d841b6` |

## Decisions

1. **Railed stock is step 233** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A railed well stays railed over its whole opening, its safe stretches too** (task 1,
   `scripts/well_drop_survey.py` `_railed`): stock's railed wells don't open over shallow drops. Highkeep's two rail
   82 % and 100 % of their edge (9 and 11 u, drops 6-22 and 2-22 u), with no open edge, though 2 and 4 u of each rail
   stand over a drop within `SAFE_FALL`. Riftseekers' railed well (12 u railed, 10.5 u open) has the same 1.8 u drop
   under both. Ours rail 17-18 % (giant, dragon), 53-59 % (troll, ogre, sarnak) and 100 % (kobold, human) of their
   opening over safe drops, so opening those stretches would make the rail follow the drop, which stock's doesn't.
   Opening every human well's safe stretches would also turn the race's railed wells open (railed 6.4 % to 0, stock
   9 %). No geometry change.

## Follow-ups

- **Riftseekers opens part of a railed well over a level run** (railed 53 %, open 47 %, all at 1.8 u). Where it
  opens is not set by the drop, and one well is too few to read a rule from. Not built.
