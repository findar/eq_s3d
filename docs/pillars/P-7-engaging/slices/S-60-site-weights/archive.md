# Archive — S-60 Site weights

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Site weights is step 60** (the user, 2026-11-30: "Keep on going"). Opened from open items whose files no step in flight owns.
2. **Stock Sites sort into our kinds by their Structures** (task 1, `site_survey.site_kind`): tower, then fire or tent
   (camp), ruin, then barn, a corral by a building or two farmhouses (farmstead), any other building (hut), stones bar
   milestones (shrine). Plains: hut 28, farmstead 26, camp 11, shrine 11, ruin 1, watchtower 0 of 77.
3. **The kind band** (task 1, `site_survey.share_band`): the stock share +- 2.64 standard errors of the difference of
   two shares (stock's count and the built count), Agresti-Caffo adjusted; 2.64 is 95 % family-wise over six kinds.
4. **The kind first, then the Group** (task 1): `_place_on_points` draws the kind, then a Group it fits that may open
   whole. Drawing the Group first is why farmsteads went missing (in the draw on 21 of 84 Sites). Supersedes step 13
   decision 9's "next fitting point in the Group order".
5. **The plains Inhabitant mix is stock's** (task 1): human 8.5, gnoll 0.5, centaur 1, orc 0.25. With step 10's mix
   (40 % non-human) no kind weights reach stock's mix. Watchtower aims at 1 % (stock 0, band 0-6 %).
6. **Off the hill, the first point starts take one recipe need each, the biggest first** (task 2); later starts as
   before. Drawing a need for every start too put Sites further apart (Normal R pooled 0.88 -> 0.97).
7. **The corpus's `outdoor_hill` moves from seed 18 to 29** (task 3, the lead's OK, 2026-11-30): task 2 moved seed 18's
   points (its World otherwise identical) and none stands over the hill now. Seeds 1-200 with a spare over the hill: 18
   before, 22 after; 29 is the lowest with side W, and also gives the corpus a point under a Kept_Clear and a Site that
   moves across rooms seeds. `outdoor_hill` joins `POINT_WORLDS` and the rooms-seed test; `outdoor_e` keeps the
   fitting-point check, not the move (one fitting point at target 1).
8. **A farmstead has three fences, not three or four** (task 1's fix, after the lead's batch): stock counts its
   corral as one object, so a farm reads 2-4 Structures; with farms a third of the Sites, a fourth fence put the
   Normal zones' Structures-per-Site p90 median at 6.00, over stock's 1.8-5.6. Five Structures keeps the pen.

## Follow-ups

- **The rooms' Kept_Clear can take an outdoor dungeon's only farmstead point** (task 2): seed 29's lies under the
  approach, which the World can't know before the rooms attach (38 of 39 seeds fit one, a wilderness 39).
