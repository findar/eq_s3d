# Archive — S-422 Conflict drops

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | A clashing pair moves through the corridors in its way (`move_pair(..., through=True)`, `clear_hits`): conflict drops 239 to 213 over seeds 1-160, no fidelity fall | `150bf81a` |
| 2 | Acceptance file, tests 422.1 and 422.2 | `86f2402d` |

## Decisions

1. **Conflict drops is step 422** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A clashing pair moves through the corridors in its way** (task 1). Over seeds 1-160 (dungeon, moderate, 12 rooms; nine races at home theme, twelve unraced themes; probe `F:\Dev Projects\eq_s3d-scratch\s422\probe422.py`) the conflict drops were 239 (raced 104, unraced 135) at `10f5dd1e`: 142 a pair with a stair (63 the stair dropped, 76 the link beside it, 3 with only narrow routes), 47 a crossing (45 on a slope), 21 two links sharing a room, 29 on one Level (raced flat builds). In nearly every stair pair the stair had routes clear of every room; at the drop its best route met only its partner out of the same room, and the partner's places clear of the stair met a third corridor. `move_pair(..., through=True)` takes the pair's places that clear each other but meet at most two other corridors, the least moved first (`PAIR_THROUGH_TRIES` 12), and moves those clear (`clear_hits`: a link by `detour`, a stair by `_reroute_stair`); after `stair_through` with door moves, and again after the U-route moves with U-routes, so a door move still comes before a U-route, and facing rooms (`ways_of`) and caves keep their rulings. Drops 239 to 213 (raced 104 to 88, unraced 135 to 125): stair pairs 142 to 130, shared room 21 to 13, one Level 29 to 23, crossings 47 unchanged.
3. **Tried and left out** (task 1): the facing walls' stair with its doors moved along them (a stair's version of `_shift_ways`, appended to `_stair_candidates`) built one link in 3360 zones (a stair's rooms are rarely a corridor apart on one axis); a link moved before taking another of its ways in `clear_hits` and in the pair's places built none more; a narrow stair route as the last resort built one more and risks a water column with no swim (step 414, froglok 58).
4. **Crossings left as they are** (task 1). A junction where one corridor meets the other needs a corridor-to-corridor joint the box builder (`generators/geometry.py`, outside this task's Owns) doesn't have; two corridors only ever meet in a room (`_resolve_crossings` splits a link through a third room). A route over or under on another Level needs a ramp down and back up on one link, which a corridor (one rise leg, `_emit_route`) can't carry. Both are follow-ups, at 47 drops the smaller cause.
5. **Owns widened to `tests/test_bridges.py`** (task 1): `test_a_spring_layouts_slot_keeps_off_a_door_too` pins seed 60's corridor ids, and one more link kept before them renumbers them. Seed 60 keeps its case (without `_slot_meets_door` corr_17 bridges room_12 with a slot over corr_25's north door; with it a Bridge is left and no slot meets a door), so the seed stays and only the pinned id moves (corr_24 to corr_25); the assertions are unchanged.

## Follow-ups

1. 130 conflict drops over seeds 1-160 are still a pair with a stair. About 40 are a stair and a straight link out of one room where the only places clear of each other move the straight link's doors out of line or onto a U-route, which the ruling that facing rooms keep a straight corridor (step 416) forbids ([P-5-350](../../OPEN.md#p-5-350)); about 30 are two stairs out of one room; the rest are a cave link with no U-route, or third corridors that can't move clear ([P-5-334](../../OPEN.md#p-5-334), [P-5-343](../../OPEN.md#p-5-343)).
2. 47 conflict drops are a link that would cross another corridor: a junction (a corridor-to-corridor joint in the box builder) or a route over or under on another Level (a corridor with a dip) would build them; both need `generators/geometry.py` and routing work. ([P-5-349](../../OPEN.md#p-5-349))
