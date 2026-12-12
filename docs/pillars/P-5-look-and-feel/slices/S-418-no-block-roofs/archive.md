# Archive — S-418 No block roofs

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Step 409's panel roofs removed: a varied race's Outline room falls as step 406 drew it, its Box room is flat; other builds byte-identical | `04aed7f7` |
| 2 | Acceptance: [step 418](../../../../acceptance/S-418-no-block-roofs.md) | `ba1781d1` |

## Decisions

1. **No block roofs is step 418** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Step 409's panels are removed, not switched off** (task 1, `04aed7f7`): a varied race's Outline room falls as step 406 drew it, its Box room is flat; flat and domed races and unraced zones build byte-identical meshes (140/140). Ceiling spread drops back (gnoll .56 -> .38, froglok .34 -> .36, sarnak .43 -> .27; stock .46, .51, .69).

## Follow-ups

1. Step 406's fall still meets a wall low in a narrow strip in some rooms (froglok 33 room_11: 5 u wide, 11.5 u under the top; others 3-4 u wide, 5-7 u down), and leaves shallow dips off the walls (4-6 u wide, 3 u down). Not blocks; a look (418.1-2) says whether it reads as a thin wall ([P-5-347](../../OPEN.md#p-5-347)).
2. Froglok's and sarnak's ceiling spread is short of stock again (.36 vs .51, .27 vs .69), as after step 406; any new way to vary their roofs must not be blocks ([P-5-348](../../OPEN.md#p-5-348)).
