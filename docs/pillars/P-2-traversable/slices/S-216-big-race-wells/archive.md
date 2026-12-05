# Archive — S-216 Big race wells

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Well-drop survey per race (`scripts/well_drop_survey.py`): an open well's drop is the corridor's height less the 6 u player, not the flight (troll 14 to giant 48 u); build next: open only where the drop is within 9.5 u, railed elsewhere | `9f428577` |

## Decisions

1. **Big race wells is step 216** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **An open well's drop is set by the corridor's height, not the flight** (task 1, `scripts/well_drop_survey.py`):
   it is the lower lane's lid less the 6 u walker (kobold 6, human 8, troll 14, ogre and sarnak 16, dragon 46,
   giant 48 u). No flight cap down to one 2 u riser brings a big race under `SAFE_FALL`.
3. **Build next: a partly open well** (task 1): open only where the two floors it parts are within `SAFE_FALL`,
   railed elsewhere; no stair length. Troll, ogre and sarnak wells read open by stock's rule (24.6-26.4 %, stock
   26 %); giant and dragon wells open a fifth of their opening and read railed. Stock opens its wells where the
   lanes run nearly level (7 of 9 open wells drop 2 u or less at the middle edge).

## Follow-ups

- **Build the partly open well** (decision 3): `well_drop` and `_well_walls` open the plane only over a floor
  pair within `SAFE_FALL` and rail the rest; then the race set's open share against stock's 26 %. Not checked in
  3D.
- **Giant and dragon wells still read railed** under the partly open well (a fifth of the opening open); a
  bigger open share for them needs lanes that run level beside each other (riftseekers' 2 u drops), a new stair
  shape.
