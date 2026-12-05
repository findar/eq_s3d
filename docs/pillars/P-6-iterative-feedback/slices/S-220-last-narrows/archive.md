# Archive — S-220 Last narrows

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow moves a bent ramp's far door far enough for its grade and slides a hall whose Bridge no longer fits; a door-clamped note names what stops the slides: of step 175's 312 resizes 4 change, each through the gate; stopped by a door 4 to 3, at the full 20% 73 to 74 | `85b86320` |

## Decisions

1. **Last narrows is step 220** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A bent straight ramp's far door may go the other way (task 1).** A straight ramp bent into a Z climbs on its jog, so `resize._slides(jogs=True)` offers its far end slid the nearest whole step that leaves the jog `width + rise / max(0.5, old grade)` long, the other way where it must; the search tries these last, after the onward slides (tried first, 5 rooms seed 3 room_1 took one over its 1 u + 5 u slides). The note says "with its far door N u the other way".
3. **A Bridge that no longer fits slides its hall (task 1).** "X's bridge would no longer fit" slides X like a door off the wall: 8 rooms seed 6 room_1's corr_2 slot came within 4.5 u (`MIN_MARGIN`) of room_1's shortened wall.
4. **A door-clamped note says what stops the slides (task 1).** "...; any more and X's door would come off the wall, and no slide frees it: <check>": the nearest slide's check that hands nothing on and isn't the door again, else the first followed slide's. Only door-off-wall clamps get it, so no other note changes.
5. **The sweep (task 1).** Step 175's 312 resizes (base `0cb1b336`): 4 changed, each built through the gate in one attempt, 308 identical (note and doc hash). 5 3 room_4 15% to 20% (corr_3 22 u north, far door 30 u the other way); 8 6 room_1 13% to 19% of 20% (corr_2 slid for its Bridge, corr_3 too; stops where corr_5's far door has 5 u of room_3's wall, too short a jog for a Z); 8 1 room_1 and room_3 stay 10% and 14%, now naming corr_4's stair: its tower lanes (10.28 u, the least 10 u) fill its middle leg and its far door has 2 u of wall, so any further slide shortens the leg (not a hall rebuild's to free). Narrows clamped by a door 4 to 3, at the full 20% 73 to 74; sweep 121.7 s to 120.8 s; 8 6 room_1 1.79 s to 3.49 s (other elements' boxes worked out once a fit, a hull test, slides kept by size and failure).

## Follow-ups

1. 8 rooms seed 1 room_1 and room_3 (10%, 14%) stay clamped by corr_4's U stair tower: freeing them needs the far room's wall longer or a tower laid another way (geometry, not a slide).
2. 8 rooms seed 6 room_1 stops at 19% of 20%: corr_5's far door has 5 u of room_3's wall, and a jog under half its width keeps it straight; a hall slides once per search.
3. **Not looked at in 3D:** 5 rooms seed 3 room_4's corr_3 (a ramp bent into a Z, ~52 u jog) and 8 rooms seed 6 room_1's four slid halls (corr_2 with its Bridge over room_4) passed the gate only.
