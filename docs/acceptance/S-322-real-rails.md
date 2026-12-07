# Step 322: Real rails

[Step 322](../pillars/P-2-traversable/slices/S-322-real-rails/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers your look at
[step 225](S-225-part-open-wells.md), for
[S-322-Req-1](../pillars/P-2-traversable/slices/S-322-real-rails/requirements.md#s-322-req-1).
Waiting on your look ([task 3](../pillars/P-2-traversable/slices/S-322-real-rails/cards/03-look.md)).

## What changed

A stair well's rail used to be a flat sheet with no thickness. Now it is built like a real rail: a thick top
rail that slopes with the stairs, held up by square posts with gaps between them. You can see through the gaps.

You still can't walk or fall through. The gaps are narrower than your body, and an invisible wall stands in
the rail, the same way stock ships build their rails.

A railed well also used to put the rail right across the landing where the stairs turn, so you could not get
from one side to the other in the game. The landing is open now.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 322.1 A troll's partly open well

A troll dungeon of 12 rooms. The stair tower from room_3 down to room_10 (corr_12) is open in places and
railed where one side is far below the other. The railed stretches now have posts and a top rail.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_race=troll&room_count=12&verticality=dramatic&seed=1&generate=1)

- [ ] **[MUST]** Use **Map** to find room_3 and room_10, and fly into the stair tower between them. Where the
      well is railed, is the rail a thick top rail on posts, not a flat sheet?
- [ ] **[MUST]** Can you see the other side of the well through the gaps between the posts?
- [ ] **[MUST]** Does the top rail slope along with the stairs, and stay level on the landings?
- [ ] **[MUST]** Are the open stretches still open, with no posts in them?
- [ ] **[SHOULD]** Do the posts and rail look like they belong to the stairs (same wall look, sitting on the
      edge of the steps), not floating or poking through a ceiling?

## 322.2 A giant's railed well

A giant dungeon of 12 rooms. The stair tower from room_4 up to room_9 (corr_8) is railed the whole way. Giants
are big, so the rail, posts and gaps are big too.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&layout=graph&dungeon_race=giant&room_count=12&verticality=dramatic&seed=3&generate=1)

- [ ] **[MUST]** Use **Map** to find room_4 and room_9, and fly into the stair tower. Is there a rail with
      posts and gaps all along the well?
- [ ] **[MUST]** At each turn of the stairs, is the landing open from one side to the other, with no rail
      across it?
- [ ] **[SHOULD]** Do the gaps look narrower than a giant, so no one could squeeze through?

## 322.3 In the game (optional)

The browser view flies, so it can't show what stops you. If you run the local server, export the troll zone
from 322.1 and walk the stair tower in the client.

- The link: build the zone from the 322.1 link, export it, and follow [the guide](../GUIDE.md).

- [ ] **[SHOULD]** Can you walk up the stairs and turn at each landing without jumping?
- [ ] **[SHOULD]** Does the rail stop you, gaps and all, from stepping or falling through to the other side?
- [ ] **[SHOULD]** Is the wall inside the rail truly invisible (no grey sheet between the posts)?

## Known, not this step

- Only a stair well's rail is built this way. A bridge deck's side rails are still flat walls (the
  corridor deck rails in `generators/geometry.py`), and a pit ramp's lip is a heap
  ([step 218](S-218-pit-ramps.md)).
- A railed well still rails every stretch, even shallow ones
  ([step 233](../pillars/P-2-traversable/slices/S-233-railed-stock/archive.md)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`MeshBuilder._well_walls`, `_well_rail`, `_rail_bar`, `_rail_posts`,
`_rail_chains`, `_rail_split`, `RAIL_CLEAR`), `generators/builder.py` (the clear texture), `core/eqg.py`
(`PREVIEW_HIDDEN`: the clear panel left out of the GLB).

Sizes, for a human (6 u tall; every size scales with the race's height): rail top 4.25 u over the line through
the steps' upper corners; top rail 0.75 u deep and 0.83 u tall (0.15 u flat sides under a 61 degree ridge);
posts 0.5 u square; gaps at most 2.4 u (a body is 3 u wide).

Stock survey (read only, `F:\everquest_rof2`): guardian `obj_leveltrd_rail` 6.7 u tall, posts 1.1-1.75 u
square about 40 u apart, a 0.5 u top rail, no hidden faces; lopingplains `obj_fence_section` pickets 0.7 u,
0.9 u apart; feerrott2 river fence balusters 1.9 u, 2.9 u apart; the ships' rails (morellcastle and
sarithcity `obj_ext_rail`, shipmvp `obj_pir_ext_rail`) are a visible rail plus 56 solid faces of a clear
`alpha` material over the whole run, the invisible wall; highkeep's railed wells are a solid 4 u parapet 2 u
thick.

Built: troll seed 1 corr_12 (partly open) 9 posts, widest gap 2.0 u (cap 3.2); giant seed 3 corr_8 (railed)
posts 1.83 u, widest gap 7.56 u (cap 8.8).

</details>
