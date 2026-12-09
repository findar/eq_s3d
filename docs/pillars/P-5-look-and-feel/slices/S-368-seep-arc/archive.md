# Archive — S-368 Seep arc

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A seep's pour leaves its lip's crest level and arcs into the column, no swim disc drawn; the column in fewer faces (`COLUMN_SIDES` 8, `COLUMN_ROW` 12 u, 3 pour rows) | `1ae242a3` |
| 2 | Acceptance: [step 368](../../../../acceptance/S-368-seep-arc.md) | `5b3f0aee` |

## Decisions

1. **Seep arc is step 368** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A seep's pour leaves its lip's crest level and arcs into the column** (task 1): `_pour` always curls from
   level (a quarter ellipse, 3 rows); a seep's lip is its source's crest, `r` out and up from the old round's foot,
   and the source draws no round there. The column's top ring is unchanged. No swim surface is drawn in the water.
3. **Low poly** (task 1, S-368-Req-2): `COLUMN_SIDES` 8, `COLUMN_ROW` 12 u, `COLUMN_POUR_ROWS` 3. Stock falls draw
   0.09 / 0.42 / 2.8 faces a unit of height (p10 / 50 / 90); the seep column went 8.8 -> 3.3 (both ways round).

## Follow-ups

- **The skirt and pool keep their own piece counts** (task 1): `COLUMN_SKIRT_ROWS` 3 and `POOL_ROUND` 4 were left as
  they were (outside this task's Owns); they shrank only with the column's sides (skirt 144 -> 96, pool 61 -> 41 faces).
  The column is still a little over stock's p90 faces a unit of height drawn both ways round; trim more if the user
  still finds it smooth.
- **Nothing marks the swim's top** (task 1): with the disc gone, a swimmer surfaces with no water surface drawn at the
  water line. Not looked at in 3D.
