# Archive — S-152 Labels apart

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A District label keeps clear of every other map label, moving to the nearest clear spot in (or nearest) its region: District label on another label 4540 pairs to 0 over 480 builds | `a2eeceaf`, `ddc31558` |

## Decisions

1. **Labels apart is step 152** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **District labels already kept off each other; what overlapped was the other labels** (task 1, checked against the
   code): step 48 (`a7656613`) keeps District labels off each other and the legend, so P-4-6 as written was done. A
   District label still covered the map's other labels (depth and role labels, race tags, room types, room ids,
   stairs, mixed tags, drop heights, the scale bar): 4540 pairs in 475 of step 45's 480 scan builds. `_place_label`
   now keeps off every label on the map (`mapview.label_boxes`, a box from each `<text>`'s own attributes).
3. **A crowded label takes the clear spot nearest its own region** (task 1): a 4 px grid over the whole map, a spot
   on the region (box centre or the point under its baseline inside it) nearest the label's spot, else the clear spot
   nearest the region; step 48's beside-a-box spot only when the map has no clear spot. A small, crowded region
   can't hold a 140 to 250 px label, so more labels sit just off their region than before (820 of 1308, median
   22 px off, vs 303, median 16 px): the price of not covering a room's labels.

## Follow-ups

- Small District regions crowded with room labels push their label just off the region (820 of 1308 labels in step
  45's scan, median 22 px, at most 221 px); a smaller or two-line label could fit inside.
- The room labels still overlap each other in small rooms (depth, role, id, race tag, type, mixed tag: tens of
  thousands of pairs over the scan); nothing keeps them apart.
