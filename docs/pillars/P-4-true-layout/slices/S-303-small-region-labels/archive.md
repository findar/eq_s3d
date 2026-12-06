# Archive — S-303 Small region labels

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A crowded District label tries 13 px, 11 px, then two lines on its region before going off it; the default spot is kept only on the region; spots tried on a 1 px grid: off-region labels 448 to 208 of 1308 in step 45's scan, no overlaps | `48aeeb6c`, `56a76c5c` |
| 1 | A crowded District label tries 11 px, then two lines, on its own region before leaving it; the spot over the region's top edge counts only when on the region: off their region 448 to 208 of 1308 in step 45's scan, no label covered | `48aeeb6c` |

## Decisions

1. **Small region labels is step 303** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A crowded District label tries four forms before it leaves its region** (task 1, `48aeeb6c`): 13 px, 11 px, then
   two lines ("District 2" over its Purpose) at 13 and 11 px; the first with a clear spot on the region wins. 11 px is
   the smallest: 9 px fitted only about 1 label in 20 more in a 144-build sample, too small to read as a District name.
3. **The spot over a region's top edge must be on the region** (task 1): pulled inside the map's width it could leave
   it while clear, and was kept; about a third of the labels off their region were these. Spots on the region are
   tried on a 1 px grid (the 4 px grid missed narrow clear spots).
4. **A District label carries its full name in `aria-label`** (task 1): a two-line one is `<tspan>`s, so its text is
   not the name. `tests/test_server.py` (outside the card's Owns, one line) reads the name from it.

## Follow-ups

- 208 of 1308 District labels (traced; 185 on a failed trace) still sit off their region in step 45's scan: regions
  whose every spot, even for an 11 px two-line label, is under a room's labels (median 19 px off, at most 178 px).
- The smaller and two-line District labels are not yet looked at in the browser.
