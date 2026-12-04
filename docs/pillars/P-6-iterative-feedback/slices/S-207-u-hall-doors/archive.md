# Archive — S-207 U hall doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow slides a U or Z hall whole (both doors, its legs and stair fit kept): narrows clamped by a door 12 to 10 of 78, at the full 20% 66 to 68, 4 changed (none smaller), each passing the gate | `21f5933b` |

## Decisions

1. **U hall doors is step 207** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A Z or U hall slides whole (task 1).** `resize._slides` offers a Z or U hall's two ends slid together, as a straight hall's (step 197): its doors are on walls along one axis, so every leg, and so its stair's fit, stays as it was, its far door judged on its own wall. Slid alone, a U's middle leg shortens, and a stair tower's two lanes fill that leg exactly. An L slides its near end only, its bend going with it.
3. **Why the 12 stop (task 1).** Freed: 5 5 room_2, 8 5 room_3 (U slid whole, now 20%). Raised: 8 1 room_1 5 to 10%, room_3 7 to 14% (U stair tower corr_4; its far door has 2 u of wall). Still stopped: a straight hall's far door runs off its wall when slid whole, and slid alone it turns into a Z (5 2 room_0, room_1; 5 3 room_4, where it also meets corr_1; 8 3 room_1, 8 6 room_1, room_3, after a U slid); a U's far door runs off its wall (8 5 room_4); not a door at all, corr_2's Bridge over 8 6 room_4 no longer fits past 4%.
4. **The sweep (task 1).** Step 175's resize sweep (312 resizes, master `176e082d`): narrows clamped by a door off the wall 12 to 10 of 78, at the full 20% 66 to 68; 4 narrows changed, none less, each built through the gate in one attempt; refused 8 before and after, none a narrow.

## Follow-ups

1. 9 narrows still stop where a hall's far door runs off its own wall when the hall slides whole (6 straight, 3 U, e.g. 5 2 room_0 at 18%, 8 1 room_1 at 10%); freeing them means sliding the far room's door off its line, or letting the far room's wall grow, past a door slide.
2. 8 6 room_4 narrows only 4%: corr_2's Bridge over it no longer fits; its note names the 20% failure (corr_6's door) rather than the one at the clamp.
