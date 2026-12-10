# Step 391: Door places

[Step 391](../pillars/P-7-engaging/slices/S-391-door-places/tasks.md) is part of
[P-7, Engaging every time](../pillars/P-7-engaging/PLAN.md), for
[S-391-Req-1](../pillars/P-7-engaging/slices/S-391-door-places/requirements.md#s-391-req-1). It
comes from your look at [step 355](S-355-door-shape.md) ("seed 2009: still see the strip") and
[step 389](S-389-intruder-links.md), which found that two goblin holes in seed 2009's room_1 sit
right in the room's corners ([P-7-169](../pillars/P-7-engaging/OPEN.md#p-7-169)). Waiting on
your look ([task 3](../pillars/P-7-engaging/slices/S-391-door-places/cards/03-look.md)).

## What changed

A door now keeps a piece of wall between it and the room's corner, as the doors in the old
dungeons do. Before, a stair or ramp's door was pushed right up to the end of its wall, leaving
a sliver of wall 2 steps wide beside it. In a giants' room that sliver is a thin strip of wall
as tall as the room. Now the door keeps about a sixteenth of the wall or more to the corner: in a
giants' room that is about 13 steps, more than half a giant.

Some stairs now go a different way, because a door can no longer sit in the corner. In seed
2009 the stair from room_1's south wall to room_3 is gone; room_2 and room_6 are joined by a
stair instead.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 391.1 The goblin holes of room_1 (seed 2009, dramatic)

Go to the giants' room **room_1**. Look at its goblin holes: the north one (to room_11), the
east one (to room_7) and the west one (to room_4). Stand in the room and look at each one, and
at the corner beside it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2009&generate=1&focus=room_1)

- [ ] **[MUST]** Does each goblin hole stand a little way along its wall, with a good piece of
      wall between it and the room's corner?
- [ ] **[MUST]** Is there no thin, giant-tall strip of wall or floor beside any hole?
- [ ] **[MUST]** Can you walk out of each goblin hole and back without getting stuck?
- [ ] **[SHOULD]** If you still see a strip, which hole is it beside? Tell the lead.

## Known, not this step

- The holes' look (dirt and rough rock) is [step 389](S-389-intruder-links.md)'s.
- A door still keeps only about a sixteenth of its wall, so in a small room it can stand close to a
  corner, as stock's often do.

<details>
<summary>Reference</summary>

Task 1: `layout.corner_margin`: a door leaves at least `DOOR_CORNER_SHARE` (0.06) of its wall
to the wall's end. A U-route stair's door (`_u_cor`, mirrored in `embed._stair_rects_drawn`)
and a straight door across a shared span (`_straight_across`: a breach, a link between two
races' sizes, a jittered layout) keep it.

Stock: 16 Classic-PoP dungeons and Kael, step 6's chamber split at 2 u cells, 1393 doorways;
the pier is the shorter run of wall beside the opening. On walls 60 u or longer (404 doors) the
pier's p10 / p25 / p50 is 1.7 / 6.0 / 14.8 u, its share of the wall 0.013 / 0.062 / 0.163, in
the zone race's H 0.15 / 0.72 / 2.0.

| Doors under 0.06 of their wall from a corner | Before | After |
|---|---|---|
| Raced (giant fortress, goblin warren, intrusion), seeds 2001-2010 and 2009 dramatic | 66 of 303 (59 stairs, 7 straight) | 0 of 305 |
| Goblin doors in giant rooms under 4 u from a corner | 11 of 31 | 0 of 32 |
| Plain graph and classic, moderate and dramatic, seeds 1-20 | 210 of 1950 | 0 of 1948 |
| Cave graph 30 rooms, Winding 2, seeds 1-20 | 253 of 1365 | 0 of 1365 |

Seed 2009 dramatic room_1 (223 u walls): corr_12 (N, to room_11), corr_11 (E, to room_7) 2 u
from the corner before, 13.4 u after; corr_5 (W, to room_4) 52.3 u before, 13.4 u after.

</details>
