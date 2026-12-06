# Archive — S-270 Relax residual

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Relax residual is step 270** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The relax settles its residual exactly** (task 1): `_project_elevation` fires on any corridor over its cap past 1e-9 (was 1e-3) and sets each floor to `max(min_k(z_k + d(k,i)), z_e - d(e,i))` by Bellman-Ford over the caps (each corridor the tighter of its ends'), so every corridor is within its cap, consistent rooms and the entrance keep their floors (no whole-layout shift). The 0.01 cap tolerance is untouched. Owns widened: `tests/test_walls_mixed.py`, `tests/test_layout_engine.py` (goldens recaptured).

## Follow-ups
