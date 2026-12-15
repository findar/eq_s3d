# Step 350: Breach throat

[Step 350](../pillars/P-5-look-and-feel/slices/S-350-breach-throat/tasks.md) is part of
[P-5, Look and feel](../pillars/P-5-look-and-feel/PLAN.md), for
[S-350-Req-1](../pillars/P-5-look-and-feel/slices/S-350-breach-throat/requirements.md#s-350-req-1). It
comes from your looks at [step 331](S-331-giant-bands.md): "i would expect the goblin passage to go
right into the wall not have a narrow path connecting it as tall as a giant", and at step 217's seed
2009: "the goblin half passage connects creating odd room layouts". Waiting on your look
([task 3](../pillars/P-5-look-and-feel/slices/S-350-breach-throat/cards/03-look.md)).

## What changed

When the goblins dig into a giants' room, their tunnel now breaks straight through the room's own
wall. Before, the room reached the hole only through a narrow arm, as wide as the hole and as tall
as the giants' room. Now the room's floor comes right up to the wall around the hole, and the wall
runs on flat for a few steps either side of it, so the broken brick has wall on both sides.

Other doors are not changed.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Use the Map to find the rooms named in each test.

## 350.1 The hole into room_5

Walk the goblins' tunnel (corr_1) from **room_7** to the giants' throne room **room_5**. The hole is
at the south end of room_5's west wall. Step out of the hole and turn around to look at it.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=moderate&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2002&generate=1&focus=room_5)

- [ ] **[MUST]** Does the tunnel come out straight into room_5, with no narrow, giant-tall arm of
      the room between the hole and the room?
- [ ] **[MUST]** Is the hole in a stretch of the room's wall, with brick wall on both sides of it?
- [ ] **[MUST]** Is there no thin wedge of brick standing at a top corner of the hole?
- [ ] **[MUST]** Can you walk from the tunnel into the room and back without getting stuck?
- [ ] **[SHOULD]** Does room_5 still look like a giants' hall, not a plain box?

## 350.2 The hole into room_1 (seed 2004, dramatic)

Walk the goblins' tunnel (corr_11, from room_10) into the giants' room **room_1**, on its east
side, and look back at the hole.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&verticality=dramatic&room_count=12&districts=1&district_relationship=intrusion&district_plan=fortress:giant,warren:goblin&seed=2004&generate=1&focus=room_1)

- [ ] **[MUST]** Does the tunnel come out straight into room_1, with no narrow, giant-tall arm of
      the room between the hole and the room?
- [ ] **[MUST]** Is the hole in a stretch of the room's wall, with brick wall on both sides of it?
- [ ] **[MUST]** Can you walk from the tunnel into the room and back without getting stuck?
- [ ] **[SHOULD]** Does the room's layout look sensible around the hole, not odd?

## Known, not this step

- An ordinary door (not a goblin hole) can still reach its room through a narrow arm, as before.
  Tell the lead if you see one and it bothers you too.
- The loose rock lies only on the tunnel side of the hole, not on the room's floor
  ([P-5-200](../pillars/P-5-look-and-feel/OPEN.md#p-5-200)).

<details>
<summary>Reference</summary>

Task 1: `outline.draw_outline` takes a room's breach doors (`wall_styles.breach_doors`, the doors
where `geometry.breach_rim_end` stands the broken rim). For each, a collar of floor
(`BREACH_COLLAR`, 6 u past each end of the door and 6 u deep) is kept, so the wall stays on the
door's plane beside the hole; a grown room (voronoi, grid) scores its Cells by the nearer of its
shape's centre and the door's middle; a facet room keeps the cut corner the collar falls in.

Raced graph 12 rooms (fortress:giant, warren:goblin, intrusion), every breach rim. "Strip" is how
many u of depth, from the wall to half the room's Box, the floor round the door's middle is no wider
than the door plus 1 u. "Ends" counts the door's ends with no wall of the room's beside them at the
head (where the brick corner wedges stood, [P-5-201](../pillars/P-5-look-and-feel/OPEN.md#p-5-201)).
Before is `29c0960a`, after is the branch head.

| Seed | Breach (host) | Strip (u), before to after | Room height (u) | Ends |
|---|---|---|---|---|
| 2001 | corr_11 (room_3 N) | 0 to 0 | | 0 to 0 |
| 2002 | corr_0 (room_2 W) | 86.5 to 0 | 73.9 | 2 to 0 |
| 2002 | corr_1 (room_11 E) | 0 to 0 | | 0 to 0 |
| 2003 | corr_11 (room_7 S) | 0 to 0 | | 0 to 0 |
| 2003 | corr_12 (room_3 N) | 0 to 0 | | 1 to 0 |
| 2004 | corr_11 (room_0 E) | 0 to 0 | | 0 to 0 |
| 2004 | corr_12 (room_1 W) | 0 to 0 | | 0 to 0 |
| 2005 | corr_11 (room_1 S) | 1.5 to 0 | 147.8 | 2 to 0 |
| 2007 | corr_11 (room_5 W) | 67 to 0 | 93.5 | 2 to 0 |
| 2008 | corr_1 (room_3 N) | 25.5 to 0 | 147.8 | 2 to 0 |
| 2010 | corr_12 (room_1 N) | 0 to 0 | | 1 to 0 |
| 2009 dramatic | corr_11 (room_1 E) | 54 to 0 | 104.5 | 2 to 0 |

Seed 2002 as built now (2026-12-14): no goblin tunnel reaches room_2 any more. The breaches are
corr_0 (from room_9) and corr_10 (from room_4), both into room_1's east wall, and corr_1 (from
room_7) into room_5's west wall, at y 329. 350.1 uses corr_1: room_5 is a giant rectangle 298 by 223
u, the tunnel's floor meets the room's at its wall (x 182), and the giants' wall stands on the
door's plane either side of the 18 u hole (15 u of it to the south, to the room's corner, and the
rest of the wall to the north), with the goblins' broken rock rim round the hole and giant wall above it.

350.2 re-picked on master c26b8aec (2026-12-14): seed 2009 dramatic no longer builds a goblin
breach. Of seeds 2001-2010 dramatic (the same other link values), 2004 has one hole into a giant
room, corr_11 (from room_10) into room_1's east wall, the same tunnel and room as before. room_1 is
a giant tee room (built, box 521 x 521 u, 62.7 u tall); the hole is 18 u wide, y -148.4 to
-130.4 on the east wall (x 292.0), and the tunnel's floor meets the room's at the wall (z 6.72
both). The room's outline reaches that wall from y -571 to -73: its floor is 498 u wide 0.5 u in
from the wall at the hole and 521 u by 40 u in (no arm), with 57 u of the giants' wall north of
the hole and 423 u south. In the glb, giant wall stands on the door's plane on both sides (about
1500 to 1600 u² in each 30 u beside the hole), with the goblins' rock rim in the hole and giant
wall over it. None of room_1's other doors (corr_2 west, corr_3 south, corr_5 north, 66 u each)
reaches it through a narrow arm, so the Known item's old seed 2009 example has no match here. The
build validates (its traversability gate ran and passed).

Seeds 2006 and 2009 (moderate) have no breach rim. The walk gate reaches 12 of 12 rooms with every
corridor passing at every seed, before and after.

</details>
