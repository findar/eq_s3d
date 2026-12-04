# Archive — S-189 Narrow clash

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow whose moved hall meets another slides that hall's door along its wall, or narrows less, naming the slide and the hall: refused 9 to 8 of 312 resizes, the 3 changed pass the gate | `d17228f5` |
| 1 | A narrow whose moved hall meets another slides that hall's door along its wall, or narrows less, and the note names the slide and the hall: the refused 5-room seed 3 room_2 narrow now applies at 13%; refused 9 to 8 of 312 resizes, the 3 changed pass the gate | `d17228f5` |

## Decisions

1. **Narrow clash is step 189** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A clash slides the door, then narrows less (task 1).** When a size makes one of the room's own halls meet another hall, `resize._fit` tries each of the two halls' doors on the room slid along its wall in whole 1 u steps, nearest first, every other hall kept where it is; the slide must pass every resize check (route kind, stair and bridge layouts, grade, hill). None passes: the bisection narrows less, sliding at each size tried. The note names the slide ("corr_1's door slid 5 u west along the N wall") and the hall that stopped it. Only a clash slides: a door coming off the wall still clamps as before.
3. **The sweep (task 1).** Step 175's resize sweep (outdoor dungeons of 5 and 8 rooms, seeds 1-6, 312 resizes): refused 9 before, 8 after, none a narrow; 3 changed, each built through the gate in one attempt: 5 rooms seed 3 room_2 refused to 13% of 20% (corr_1 slid 5 u; further west its stair no longer fits, and corr_3 can't slide without turning from straight to a Z), seed 3 room_1 5% to 18%, seed 4 room_1 4% to 7%.

## Follow-ups

1. Many narrows clamp because a door "would come off the wall" (the door keeps its place along the wall as the wall shortens): sliding those doors inward too would free more of each narrow.
