# Archive — S-309 District labels fit

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A District label that can't fit pushes depth numbers aside and, past that, sits off its region with a leader line: off-region labels 208 to 73 of 1308 (traced), 185 to 61 (failed trace) | `57a92057`, `7872959f` |

## Decisions

1. **District labels fit is step 309** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A room's depth number yields its spot to a crowded District label** (task 1, `57a92057`): only where no form
   (step 303) has a clear spot on the region otherwise; the depth numbers are then placed again round the District
   labels (in their room, else joining its label block, step 160). Every other label is still kept clear.
3. **A District label still off its region gets a leader line** (task 1) in its District's colour, from its box to
   the region's nearest edge (`district-leader`). Step 45's scan, off their region: traced 208 to 73, failed trace
   187 to 61, no label covered.

## Follow-ups

- 73 of 1308 District labels (traced; 61 on a failed trace) still sit off their region, now with a leader line
  (median 61 px off, at most 178 px): regions covered by stairs, drop heights and other fixed labels even with the
  depth numbers gone.
- The moved depth numbers and the District leader lines are not yet looked at in the browser.
