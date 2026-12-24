# Archive — S-335 Water column shape

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Shape the column: A water column is drawn as falling water, not a box | `5cd33514` |
| 2 | Acceptance section | `5d78540f`, `0e3d4b25` |
| 3 | The look: dropped 2026-12-21: replaced by step 368 | — |

## Decisions

1. **Water column shape is step 335**. Opened from open items whose files no step in flight owns.

2. **The column's shape** (task 1, `generators/shafts.py` `_Column`, `_waterfall`). The drawn fall is a 12-sided
   column inside the pillar's box, a row every 6 u: the box's rounded square at the top (so the seep's sheet and the
   stream's mouth meet a side), easing to an ellipse over one box side, then its radius wanders 8% and ripples 4%,
   scaled so no point leaves the box. A 3 u foam skirt flares to about 1.5x on the pool; the pool rings the skirt.
   The swim region stays the box (EQ regions are boxes). UVs run round by arc length and down at 0.35 of that, so
   the still texture streaks down. Faces a column 28 -> 952-2680 (median 1192); the gate's reports are identical
   over step 139's 160 plans.
3. **No new fall material** (task 1). Stock's falls are animated (Kedge Keep's `W2ANIM1`); ours would need a
   scrolling material, which the exporter (`core/`) and the GLB don't write. Not in this step's Owns: a follow-up.

## Follow-ups

- **The fall's texture stands still.** Stock falls animate (Kedge Keep `W2ANIM1`); a scrolling material
  (`e_fSlide1Y` is named in `core/ter.py` but nothing writes it) in the EQG and GLB would make it run.
- **The swim box is wider than the drawn water** at the column's round sides (up to about 15% of the box at a
  corner); a player can be swimming just outside the drawn water. EQ regions are boxes, so this stays unless the
  region is split into a stack of smaller boxes.
