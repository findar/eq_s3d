# Step 140: Stair walls

[Step 140](../pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers your look at
[step 117's long stair](S-117-stair-shapes.md#1171-a-long-stair-with-real-flights): "the stairs are a bit tight. i
would expect some thickness in the wall divider unless we opted to go without which would also look acceptable in
some cases", for [S-140-Req-1](../pillars/P-2-traversable/slices/S-140-stair-walls/requirements.md#s-140-req-1) and
[S-140-Req-2](../pillars/P-2-traversable/slices/S-140-stair-walls/requirements.md#s-140-req-2).
Waiting on your look ([task 4](../pillars/P-2-traversable/slices/S-140-stair-walls/cards/04-look.md)).

## What changed

A stair that turns back has two lanes side by side: you climb up one and come back up the other. They used to touch,
with only a paper-thin wall between them, and on a short corridor a lane could be as narrow as one person. Now a thick
wall stands between the two lanes, about as thick as the ones in the old dungeons (a human's arm span), and a lane is
never narrower than the old dungeons' narrowest stair. Where a corridor is too short for the thick wall and two wide
lanes, the lanes stay side by side with no thick wall, as the old dungeons sometimes do. The stair you looked at in step 117 had
lanes half as wide as its corridor; it now gets full-width lanes.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 140.1 A stair tower with a thick wall between its lanes

The same zone as [step 117's long stair](S-117-stair-shapes.md#1171-a-long-stair-with-real-flights): a human dungeon
of 12 rooms. The stair from room_5 down to room_6 drops about 21 human heights in twelve flights, turning at every
landing. (The narrow stair you saw from room_7 to room_6 is gone: its corridor was too short for lanes as wide as the
old dungeons', so the dungeon is laid out round it.)

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find room_5 and room_6. Walk down the stair from room_5 to room_6 and back up. Can
      you do it without jumping or falling?
- [ ] **[MUST]** Are the stairs wide enough now: does each lane feel as wide as the corridor that leads to it?
- [ ] **[MUST]** Look at the end of the wall between the two lanes where you turn on a landing. Does it look like a
      thick wall (about as thick as your arms spread out), not a thin sheet?
- [ ] **[MUST]** Where you turn round that wall's end, is it closed (no gap where you can see into the wall or
      between the floors)?
- [ ] **[MUST]** Is there room over your head on every step and landing?
- [ ] **[SHOULD]** Does the stairwell look like one someone built, with a solid wall down its middle?

## 140.2 A stair tower with no thick wall

A human dungeon of 12 rooms. The stair from room_1 down to room_3 sits on a corridor too short for the thick wall and
two lanes as wide as the old dungeons', so its lanes stay side by side with only a thin wall between them, as some old
dungeons build them. The stair from room_8 up to room_9 in the same zone has the thick wall, to compare.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=1&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1 and room_3. Walk down the stair between them and back up. Can you do it
      without jumping or falling?
- [ ] **[MUST]** Are its lanes still wide enough to climb comfortably (wider than one person)?
- [ ] **[SHOULD]** Next to the stair from room_8 to room_9, does going without the thick wall look acceptable here?

## Known, not this step

- No stair is left open in the middle with no wall at all (a stairwell you can look down). None of the old dungeons'
  turning stairs that sit side by side does that: each has a wall between its lanes
  ([archive follow-up](../pillars/P-2-traversable/slices/S-140-stair-walls/archive.md#follow-ups)).
- A long climb in a default dungeon is always a stair tower now, so a stair that turns back only once is rare; this
  step changes both the same way.
- Some earlier stair tests point at rooms whose stair moved
  ([archive follow-up](../pillars/P-2-traversable/slices/S-140-stair-walls/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`DIVIDER_H`, `LANE_H`, `LANE_MIN_H`, `least_lane`, `wide_lane`, `stair_walls`,
`lane_edges`, `StairLayout.divider`, `StairLayout.narrow`; the dividing wall in `_add_planned_stair`, its end capped at each landing across both lanes).

Builds (each validated in one attempt at the link's seed, through the page's own generate route):

| Test | Build | Stairs (corridor, rooms, shape, lane, wall) |
|---|---|---|
| 140.1 | dungeon, 12 rooms, seed 13 | corr_9 room_5→room_6 tower, 126.7 u down, 12 flights, 18 u lanes, 5 u wall; corr_1 room_5→room_3 tower, 16.1 u lanes, 5 u wall; corr_6 room_2→room_1 water column. Before: corr_3 room_7→room_6 tower with 9 u lanes and no wall |
| 140.2 | dungeon, 12 rooms, seed 1 | corr_5 room_1→room_3 tower, 13.2 u lanes, no wall; corr_7 room_4→room_7 tower, 14.6 u lanes, no wall; corr_8 room_8→room_9 tower, 18 u lanes, 5 u wall |

Stock survey (42 Classic-PoP dungeons, the turning stairs whose two lanes run side by side: 6, in hole, mistmoore,
unrest and highkeep): lanes 10-12.2 u (12.2 u p50); the gap between lanes 2, 2, 2, 8, 10 and 12 u (5 u p50), walled on
both sides every time (two not to full height); open wells 0 of 6.

The stair sweep (dungeon, temple and fortress, seeds 1-40, moderate and dramatic, 10 rooms, 240 builds; master
9fc01fd6 before):

| | Before | After |
|---|---|---|
| Builds through the gate | 240 / 240 | 240 / 240 |
| Stairs | 534 (479 towers, 40 spirals, 15 water columns) | 526 (469 towers, 44 spirals, 12 water columns, 1 straight) |
| Lane width (min / median / max) | 6.0 / 18 / 18 u | 10.3 / 18 / 18 u |
| Lanes under stock's 12.2 u | 91 (54 under 10 u) | 32 (none under 10 u), where no route held wider |
| Dividing wall | none | 5 u in 384 of 469 towers; none in 85 |
| Stairwell along the leg | 12 / 36 / 36 u | 20.6 / 41 / 41 u |

8 stairs fewer over the sweep: a leg too short for two 10 u lanes no longer folds. Every room is still reached in
every build. (The first cut, before the batch fix, kept every lane at 12.2 u at least: 519 stairs, 20 no longer laid,
12 loops fewer, and the big races fell under their loop band.)

Tests: `tests/test_stair_geometry.py` (`test_tower_has_headroom_over_every_floor` reads the wall).

</details>
