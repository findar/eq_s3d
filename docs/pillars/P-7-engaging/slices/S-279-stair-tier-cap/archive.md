# Archive — S-279 Stair tier cap

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A stair breach past its bound runs no longer than the bound plus its climb laid straight (treads and a landing per flight), in step 203's longer-stair tier and the `_last_breach` fallback; a stair takes the first clear route within the cap (`_stair_in_cap`): breaches 145 to 145, laid stairs over the cap 4 to 0 (16/2006 room_2-room_8 699 u to 268 u); step 276's patch still fails the goblin lengths, P-7-112 open | `883e7221`, `c2caa76d` |

## Decisions

1. **Stair tier cap is step 279** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A stair past its bound runs no longer than the bound plus its climb's flights in a line** (task 1,
   P-7-114). Step 203's longer-stair tier now lays a stair only where its route door to door is within the
   bound (and hall cap) plus the run its climb needs laid straight: every tread and a landing between each
   flight, as `stair_plan` plans them in the corridor's H (`_stair_climb_run`, `_stair_too_long`). Where its
   first clear route runs past that, the first clear route of stock's lanes within it is its pick
   (`_stair_in_cap`, `_stair_route`): `_shape` takes a stair's first clear route, and raced graph moderate 16
   seed 2006's room_2-room_8 took a 699 u U-route on an 81 u climb where a 268 u one stood clear (cap 273 u).
   The cap alone lost 3 breaches (145 -> 142); with the route pick none (145 -> 145), no laid stair over the cap.
3. **The cap also holds where a room is made for a breach** (task 1; the lead approved widening the task
   past the tier): `_last_breach` (step 169) laid stairs with no length check at all; 16/2006's 699 u stair
   came from there. Its candidates now pass `_stair_in_cap` too.
4. **Step 276's patch (the seat counting its own Threshold) is still not landed** (task 1, P-7-112 stays
   open). On top of the cap it lays 147 breaches (16/2004 and 16/2020 gain one, no laid stair over the cap),
   but `test_goblin_links_keep_goblin_lengths[graph-16-2004]` still fails (median 64.4 H > 60 H): 16/2004's
   room_1-room_12 is laid at 530 u on a 215 u climb (cap 617 u) and the floors move to a 98 u climb after the
   pass; 16/2020's room_4-room_8 is laid at 413 u (cap 439 u) and rerouted to 813 u after it.

## Follow-ups

- The cap holds where a breach is laid, not as built: floors move after the breach pass and the crossing and
  conflict passes reroute stairs (`_reroute_stair`, past nothing but the hall cap). Built breach stairs past
  the cap over raced graph moderate 12 and 16 seeds 2001-2030: 7 -> 6 (12/2006 room_6-room_11 467 u on 78 u;
  12/2007 room_3-room_8 519 u on 87 u; 16/2001 room_4-room_14 laid 103 u, built 949 u on 75 u; 16/2011
  room_4-room_11 laid 248 u, built 924 u; 16/2014 room_4-room_5 laid 464 u, built 964 u; 16/2016 room_0-room_5
  493 u on 98 u). Holding it as built is what P-7-112's retry (step 276's patch) needs.
