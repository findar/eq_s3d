# Step 118: Stair towers

[Step 118](../pillars/P-2-traversable/slices/S-118-stair-towers/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers your call on step 117's long stairs, "Turn at
each landing" ([P-2-38](../pillars/P-2-traversable/OPEN.md#p-2-38)), and with it the cave stair step 117 lost
([P-2-40](../pillars/P-2-traversable/OPEN.md#p-2-40)) and the risers a bit under stock's
([P-2-41](../pillars/P-2-traversable/OPEN.md#p-2-41)), for
[S-118-Req-1](../pillars/P-2-traversable/slices/S-118-stair-towers/requirements.md#s-118-req-1) and
[S-118-Req-2](../pillars/P-2-traversable/slices/S-118-stair-towers/requirements.md#s-118-req-2).
Looked at by the user on 2026-12-02: "stair towers look great" ([task 3](../pillars/P-2-traversable/slices/S-118-stair-towers/cards/03-look.md)).

## What changed

A long stair is now built like the stairwell of a tall building. You climb one flight away from the corridor, turn
round on a landing, climb the next flight back over the one below, turn round on a landing again, and so on up. Every
flight turns at its landing, and there is room over your head on every step, even where another flight passes
overhead. The stairwell is only one flight long plus the two landings where you turn, so a big climb takes about a
third of the floor it used to, and a cave stair step 117 had to drop for lack of room is back.

The steps are stock's 2-unit risers again (they had come out a little lower). A stair of only a few flights that
can't stack with room over your head still turns once, as before, and its map label says "switchback". A tower's
label on the map says "stair tower".

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 118.1 A long stair that turns at every landing

> Since [step 140](../pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) widened the stairs, this long climb is the stair from **room_5** down to room_6; read room_5 wherever this test says room_7.

A human dungeon of 12 rooms. The stair from room_7 down to room_6 drops about 22 human heights in twelve flights.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find room_7 and room_6. Is the stair between them labelled "stair tower" on every map
      layer it crosses?
- [ ] **[MUST]** Walk down the stair from room_7 to room_6 and back up. Can you do it without jumping or falling?
- [ ] **[MUST]** Does every flight end at a landing where you turn round to the next flight, like a stairwell in a
      building (no two flights in a line)?
- [ ] **[MUST]** On every step and landing, is there room over your head, with the flight above you closed off by a
      ceiling (no gap where you can see or fall into it)?
- [ ] **[MUST]** Where the stair leaves the corridor at the top and at the bottom, is the wall closed round it (no
      gap to the outside)?
- [ ] **[SHOULD]** Does the stairwell look like one someone built, about one flight long?

## 118.2 The cave stair that fits again

A cave of 12 rooms at Winding 2. Step 117 dropped the stair from room_2 up to room_5: its stairwell was too long to
fit beside the next corridor. As a tower it fits.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&dungeon_theme=cave&layout=graph&room_count=12&winding=2&seed=2&generate=1)

- [ ] **[MUST]** Use **Map** to find room_2 and room_5. Is there a stair between them, labelled "stair tower"?
- [ ] **[MUST]** Walk up it from room_2 to room_5 and back down. Can you do it without jumping or falling, turning at
      every landing?
- [ ] **[MUST]** Is there room over your head all the way?
- [ ] **[SHOULD]** Does the corridor from room_9 to room_7 still pass the stairwell without running into it?

## Known, not this step

- Spiral stairs are rarer still: a tower's stairwell fits wherever a spiral's would, so a spiral is only built where
  the flights are too short to stack ([P-2-39](../pillars/P-2-traversable/OPEN.md#p-2-39),
  [archive follow-up](../pillars/P-2-traversable/slices/S-118-stair-towers/archive.md#follow-ups)).
- A stair walked down has one riser less room over the end of each step than walked up, as every stair has since
  stairs were built (the ceiling follows the steps' line); it never comes under the player's height.

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`tower_clears`, `TOWER_SLAB_H`, `tower_pieces`, `_fold_walk`, `share_risers` and
`stair_plan`, `tower_stairwells`), `analyzer/traverse.py` (`_route_floor_z_at` reads a tower's storeys),
`generators/mapgeom.py` (`depth_bands` leaves a tower's storeys out of the band cuts), `generators/builder.py`
(`stair_shape` names a `tower`).

Builds (validated in one attempt at the link's seed):

| Test | Build | Climbs (corridor, rooms, shape) |
|---|---|---|
| 118.1 | dungeon, 12 rooms, seed 13 | corr_3 room_7→room_6 tower, 129.5 u, 12 flights of 5-6 risers of 1.99 u, a 44 u deep stairwell; corr_11 room_5→room_3 tower, 10 flights, 54 u deep; corr_6 room_2→room_1 water column |
| 118.2 | cave, graph, 12 rooms, Winding 2, seed 2 | corr_3 room_2→room_5 tower, 103.2 u, 10 flights, 49 u deep (step 117: 158 u, dropped); corr_6 room_4→room_5 tower, 8 flights; corr_12 room_8→room_11 tower, 10 flights |

The stair sweep: dungeon, temple and fortress, seeds 1-40, moderate and dramatic (240 builds), before (master
29e7398a) and after this step. Every build passes the walk gate both times.

| | Before | After |
|---|---|---|
| Folded stairs | 512 switchbacks in a line | 512 towers, 1 switchback in a line |
| Stairwell depth (min / median / max) | 124 / 160 / 315 u | 41 / 54 / 145 u |
| Turns a stair (min / median / max) | 1 / 1 / 1 | 1 / 9 / 19 |
| Risers a flight (min / median / max) | 5 / 6 / 6 | 4 / 5 / 6 |
| Riser height (min / median / max) | 1.70 / 1.70 / 2.00 u | 1.96 / 2.00 / 2.00 u |
| Risers at stock's 2 u | 0.2 % | 91 % |
| Water columns | 14 | 15 |

Tests: `tests/test_stair_geometry.py` (`test_long_climb_rests_at_landings`, `test_tower_has_headroom_over_every_floor`,
`test_risers_stay_at_stock_height_where_the_cap_allows`, `test_crossing_check_reads_the_stair_floor`),
`tests/test_level_sidecar_maps.py`, `tests/test_eqmap.py` (`test_s116_a_real_stair_is_labelled_on_three_layers`).

</details>
