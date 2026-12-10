# Archive — S-397 Race height and finish

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Race height and finish is step 397** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A race's height centre is its medium room** (task 1): `semantics.ROOM_HEIGHT_CENTRE`
   (H), each Size_Class step the band's x1.41 about it, clamped to [2.5 H, 10 H]; the dragon
   keeps 5 H. A human's tiny and small rooms stand at 2.5 H, the corridors' height, so they
   can't be lowered by an edit.
3. **No finish bell for the human yet** (task 1): the human builder is `dungeon_race` "",
   which is every un-raced zone; a human 9 bell pulled a no-race cave from 0.81 rough to 0.08
   and a no-race warren from 0.94 to 0.18. The human's 9 waits for a named human builder race;
   a no-race fortress already peaks at 8 through its theme. Giant takes 6 until P-5-279.

## Follow-ups

- The warren races' median room sits under their centre (goblin 2.5 H against 3.0, gnoll
  4.4 against 5.5, kobold 3.0 against 3.7, troll and ogre 3.7 against 4.6): the warren's low
  room types (ceiling x0.8) and its many small rooms. Decide after the look whether the centre
  should be the zone's median room instead of its medium one.
- The human's finish 9 (S-397-Req-2) needs a human builder race distinct from "no race"
  (decision 3).
- Four of 200 home-theme draws (seeds 1-20) fail the walk gate on one attempt with "no floor
  through the frame" (kobold 4 corr_10, kobold 18 corr_4, ogre 8 corr_1, froglok 18 corr_4),
  before and after this step; the pipeline retries them on a fresh seed.
- Outdoor dungeon seed 18 (5 rooms, no race) no longer plans a Tunnel within the bar (388 u
  against 380; 1 of 300 plans over 5, 8 and 12 rooms seeds 1-100, 0 before), so the slow
  `test_site_points` farmstead sweep over seeds 1-39 fails at it. The fix is in
  `generators/outdoor_dungeon.py` or the sweep, outside task 1's Owns.
- Lower rooms hold fewer daises (`room_layouts.MIN_HEAD_H`, 2 H over the dais): graph dramatic
  21 rooms, seeds 0-19, fortress 37 then 18, temple 87 then 74, cave 7 then 5. Look whether
  low races' rooms want a lower dais rather than none.
- A room at the band floor (a human's tiny and small rooms, 2.5 H) is as tall as its
  corridors, so the lower_room edit refuses it.
