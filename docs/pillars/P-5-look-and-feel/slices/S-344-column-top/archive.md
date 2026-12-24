# Archive — S-344 Column top

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Round the top: The water column has no square: round top, pour, round pool | `f8e3ed9a` |
| 2 | Acceptance section: Step 344 column top | `bcc89f15` |
| 3 | The look: dropped 2026-12-21: replaced by step 368 | — |

## Decisions

1. **Column top is step 344**. Opened from open items whose files no step in flight owns.

2. **Nothing square over the water** (task 1). The squares were the page's Regions overlay (every water region
   drawn as a translucent box that hid the round fall), the column's rounded-square top rows and water-line slab,
   and the rectangular pool. `web/src/scene.ts` `overlayRegions` never draws a water region (the box stays in the
   sidecar and the .eqg); the column is the box's ellipse all the way up; what feeds it pours into its round top
   over half the box's side (`_pour`: a stream curls over its lip from level, a seep's sheet bends in); the pool's
   edge is an ellipse cut by the shaft's walls. Widened Owns: `tests/test_region_overlay.py` (new, the scene.ts test).
   Step 139's 160 plans: square top corners 208 -> 0, free pool corners 104 -> 0, gate reports identical.

## Follow-ups

- **4 columns are drawn 1.25 u off their swim box** (dungeon and cave 30 rooms: seed 13 moderate corr_15, seed 16
  dramatic corr_10). The build's stair layout (`geometry` `_layout_stair` with its avoid list) differs from the
  `stair_layout(cor, rooms)` that `shaft_region` reads, so the drawn water and the swim box disagree.
- **The spring's fall is still a flat sheet** into the stream's channel (rectangular, at the channel's head), and a
  seep's sheet off its lip is flat until it bends into the column. Neither is the column's top; round them if seen.
- **Lava regions still draw as boxes** in the Regions overlay, over the drawn lava; the same call as water may suit.
