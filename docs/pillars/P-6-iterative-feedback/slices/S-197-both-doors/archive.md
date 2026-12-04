# Archive — S-197 Both doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow slides a straight hall whole (its far room's door with it) and each door that would come off the wall in turn, naming each slide: narrows clamped by a door 25 to 12 of 78, 27 changed (20 larger, 66 now the full 20%), each passing the gate | `2ebfefdb` |

## Decisions

1. **Both doors is step 197** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A straight hall slides whole, and doors slide in turn (task 1).** `resize._slides` also offers a straight hall's two ends slid together (after its one end, at each place), so it stays straight and its far room's door moves with it, judged on the far wall as built; when a slide only hands the failure to another hall not yet slid, that hall slides in turn (the nearest such slide, followed once). The note names every slide and says "with its far door" where the far room's door moved, a straight hall's `from` end included.
3. **The sweep (task 1).** Step 175's resize sweep (312 resizes, master `1ad6109e`): narrows clamped by a door off the wall 25 to 12 of 78, at the full 20% 51 to 66; 27 narrows changed, none less (20 larger, e.g. 8 rooms seed 3 room_3 6% to 20%), each built through the gate in one attempt; refused 8 before and after, none a narrow.

## Follow-ups

1. 12 narrows still stop at a door off the wall; e.g. 8 rooms seed 1 room_1 (5%): corr_4 is a U hall, and every slide that puts its door back on the wall leaves its stair no longer fitting or turns it round.
