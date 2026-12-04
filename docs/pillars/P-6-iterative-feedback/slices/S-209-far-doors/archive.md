# Archive — S-209 Far doors

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A narrow slides a hall's far door part of the way (a straight hall bending into a Z), searches each kind of slide nearest first, and its note names the check that stopped it: narrows stopped by a door 10 to 4 of 78, at the full 20% 68 to 73, 8 changed, each passing the gate | `5f6013a8` |

## Decisions

1. **Far doors is step 209** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A far door slides part of the way (task 1).** Where a straight, Z or U hall slid whole would take its far door off the far room's wall, `resize._slides` also offers its far end slid as far as that wall has room for (whole 1 u steps); a straight hall then bends into a Z (each stub running as its one leg did, allowed only for such a slide), a Z or U hall's middle leg grows or shrinks, and the stair, Bridge and grade checks hold as before. The note says "with its far door N u". The onward search follows the nearest slide of each form (alone, whole, part way) that hands the failure on, nearest first, till one passes.
3. **A clamped note names the check just past the clamp (task 1).** `fit`'s `why` is the check failed at the bisection's last failing size, in the ask's words where it is the same check (so a ramp's grade keeps the ask's number).
4. **The sweep (task 1).** Step 175's resize sweep (312 resizes, master `aec661b4`): narrows clamped by a door off the wall 10 to 4 of 78, at the full 20% 68 to 73; 8 resizes changed, each built through the gate in one attempt: 5 freed to 20% (5 2 room_0 18%, room_1 10%; 8 3 room_1 17%; 8 5 room_4 18%; 8 6 room_3 16%), 5 5 room_1 now the full 20% at the ask (a hair under before), its two doors sliding 1 u further, 8 6 room_4's note names corr_2's Bridge, 8 2 room_3's widen note names corr_1 meeting room_3 (the check at its 10% clamp; it named corr_2's grade at 25%); refused 8 before and after, none a narrow. 8 6 room_1's narrow takes ~45 s (24 s before), the deepest slide search in the sweep.

## Follow-ups

1. 4 narrows still stop at a door off the wall: 5 3 room_4 (15%, corr_3 a straight ramp: bent into a Z its jog is too short for the rise), 8 1 room_1 and room_3 (10%, 14%: corr_4's U stair tower, whose far door has 2 u of wall, and whose middle leg can't shrink and keep its lanes), 8 6 room_1 (13%: every slide that frees corr_5 and corr_6 leaves corr_2's Bridge no longer fitting or its door off the wall).
2. A narrow's slide search can take ~45 s (8 6 room_1); a cap or a smarter order would keep the web loop snappy.
- **The bent Z halls weren't looked at in 3D** (the lead, at merge): corr_0 in 5 rooms seed 2 room_0 and room_1, corr_5 in
  8 rooms seed 6 room_3, each an 18-wide hall with a ~5 u jog, passed the gate only.
