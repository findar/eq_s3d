# Archive — S-282 Cap as built

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `_stair_cap` judges a breach stair on its climb as the floors stand; `_route_fits`, `_shape` and `_reroute_stair` keep a breach stair within it on the built zone; a seat counts its own Threshold (step 276's patch): built stairs over the cap 6 to 0, breaches 145 to 146 (16/2004 and 16/2020 gain, 16/2011 loses one it had only past the cap), goblin lengths hold | `c5cfd537`, `86955de8`, `527fa7b1` |

## Decisions

1. **Cap as built is step 282** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A breach stair holds its cap on the floors as they stand** (task 1, P-7-115). `_stair_cap` is step 279's
   cap (bound and hall cap plus `_stair_climb_run`) on the current climb; `_route_fits` holds it, `_shape`
   keeps a reroute's pick only within it, and `_reroute_stair` never moves a breach stair past it (it skips
   the route, so the conflict pass drops the loop instead). Built breach stairs over the cap 6 -> 0; alone it
   costs 16/2011's room_4-room_11 (924 u on a 333 u cap: every route within the cap clashes with
   room_4-room_9), 145 -> 144.
3. **Step 276's patch lands on the held cap** (task 1, P-7-112): a seat counts its own Threshold. Breaches
   144 -> 146 (145 at master): 16/2004 room_1-room_12 243 u (cap 323), 16/2020 room_4-room_8 413 u (cap
   439); `test_goblin_links_keep_goblin_lengths` holds, no stair over the cap, no golden moved.

## Follow-ups

- Raced graph moderate 16 seed 2011: the giant-goblin pair keeps 2 links; its third (room_4-room_11) stood
  only on a 924 u route, and every route within its 333 u cap clashes with room_4-room_9 (a link on one
  Level the conflict pass can't reroute).
- Step 282's held routes (12/2006 room_6-room_11 409 u, 16/2014 room_4-room_5 249 u, 16/2016 room_0-room_5
  386 u, 16/2004 room_1-room_12, 16/2020 room_4-room_8) are not looked at in 3D.
