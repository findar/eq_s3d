# Step 117: Stair shapes

[Step 117](../pillars/P-2-traversable/slices/S-117-stair-shapes/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers your look at master 58eb5e3:
[P-2-35](../pillars/P-2-traversable/OPEN.md#p-2-35) (stops that don't make sense),
[P-2-34](../pillars/P-2-traversable/OPEN.md#p-2-34) (a room of water where you expected a waterfall) and
[P-2-36](../pillars/P-2-traversable/OPEN.md#p-2-36) (a spiral's ceiling as jagged as its floor), for
[S-117-Req-1](../pillars/P-2-traversable/slices/S-117-stair-shapes/requirements.md#s-117-req-1),
[S-117-Req-2](../pillars/P-2-traversable/slices/S-117-stair-shapes/requirements.md#s-117-req-2) and
[S-117-Req-3](../pillars/P-2-traversable/slices/S-117-stair-shapes/requirements.md#s-117-req-3).
Waiting on your look ([task 5](../pillars/P-2-traversable/slices/S-117-stair-shapes/cards/05-look.md)).

## What changed

A real flight of stairs climbs about two of your own heights, then you reach a landing. Our flights were nearly four
heights tall, the landings were shallower than the stair was wide, and the way back in a stair that turns had a long
flat bit before its first step. Now each flight climbs at most two heights of the race it is built for (the same
steps as before: stock's 2-unit risers and 3-unit treads), the landing where a stair turns back is at least as deep
as the stair is wide, the ones between two flights in a line are stock's depth, and both halves of a turning stair have the same flights, so every stop is a landing.

A water column is now a **waterfall**: a narrow pillar of falling water in a dry shaft, with a shallow pool at its
foot. You walk across the shaft's floor to the pillar and swim up it, and climb out at the top. A spiral stair's
ceiling is now a smooth slope that climbs with the stairs, not steps.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link. The viewer flies, so to "swim"
the waterfall, fly up inside it.

## 117.1 A long stair with real flights

> Since [step 140](../pillars/P-2-traversable/slices/S-140-stair-walls/tasks.md) widened the stairs, this long climb is the stair from **room_5** down to room_6; read room_5 wherever this test says room_7.

A human dungeon of 12 rooms. The stair from room_7 down to room_6 drops about 22 human heights, as a real stair
would over many floors of a building. It turns back once beside its corridor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find room_7 and room_6. Walk down the stair from room_7 to room_6 and back up. Can
      you do it without jumping or falling?
- [ ] **[MUST]** Does each flight look about as tall as a real flight between two floors: about two of your heights,
      then a landing?
- [ ] **[MUST]** Is every landing deep enough to read as a place to stop, and the one where the stair turns back at
      least as deep as the stair is wide?
- [ ] **[MUST]** Going down and back up, is there any flat stretch that isn't a landing between two flights (like
      the long flat start the turning stair used to have)? It should be no.
- [ ] **[SHOULD]** Does the stair as a whole look like one someone built, with its stops where you'd expect them?

## 117.2 A waterfall, not a room of water

The same zone. From room_2 down to room_1 there is no stair: a waterfall falls down a shaft beside the corridor.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find room_1. Go into its corridor toward room_2. Do you come out on the dry floor of a
      shaft, with a narrow pillar of falling water in it (not a shaft full of water)?
- [ ] **[MUST]** Is there a shallow pool round the foot of the pillar?
- [ ] **[MUST]** Fly into the pillar and up it. At the top, does it come out at the upper corridor's opening, so you
      can step out toward room_2?
- [ ] **[MUST]** From the upper opening, looking out, do you see the water falling past from the ceiling to the
      pool below?
- [ ] **[SHOULD]** Does it read as a waterfall you could swim up, like a stock dungeon's?

## 117.3 A spiral stair's smooth ceiling

A human dungeon of 30 rooms. The drop from room_10 down to room_18 had no room beside its corridor for a stair that
turns back, so it is a spiral stair round a post.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=42&generate=1)

- [ ] **[MUST]** Use **Map** to find room_10 and room_18. Walk down the spiral and back up it and look up as you go. Is the ceiling a
      smooth slope that climbs with the stairs, with no steps in it?
- [ ] **[MUST]** Is there room over your head on every step and landing?
- [ ] **[MUST]** Where the spiral meets each corridor, is the ceiling closed (no gap to the outside)?
- [ ] **[SHOULD]** Do the flights round the post now have landings between them?

## Known, not this step

- A stair taller than a few floors still turns back only once beside its corridor, so a very long climb is a long
  straight run of flights and landings in each half. Folding it more than once would need a new stairwell shape
  ([archive follow-up](../pillars/P-2-traversable/slices/S-117-stair-shapes/archive.md#follow-ups)).

<details>
<summary>Reference</summary>

Code: `generators/geometry.py` (`FLIGHT_RISE_H` = 2 H, the landing `LANDING_H × H` and a Switchback's far
landing at least its lane in `_layout_stair`, an even flight count for a Switchback in `stair_plan`; `spiral_lid` for the spiral's ceiling) and
`generators/shafts.py` (`shaft_rect`, `column_rect`, `build_shaft`, `_waterfall`).

Builds (validated in one attempt at the link's seed):

| Test | Build | Climbs (corridor, rooms, shape) |
|---|---|---|
| 117.1, 117.2 | dungeon, 12 rooms, seed 13 | corr_3 room_7→room_6 switchback, 12 flights of 6 risers, 13 u landings; corr_11 room_5→room_3 switchback, 10 flights; corr_6 room_2→room_1 water column (102 u) |
| 117.3 | dungeon, 30 rooms, seed 42 (seed 35 before step 140, which built a tower there by then) | corr_25 room_10→room_18 spiral, 10 flights turning 4 times; corr_10, corr_11, corr_18 stair towers |

Measurements (seeds 1-40, dungeon, temple and fortress at moderate and dramatic, 10 rooms, 240 builds, before → after):
risers a flight 11/11/13 → 5/6/6 (min/median/max); a flight's rise 3.4-4.2 H → 1.6-2.0 H; landings a stair 3/4/9 →
7/9/19; landing depth 13 u → 13 u (stock's p50; a Switchback's turning landing a lane deep); Switchbacks starting their second lane level 488 of 511 → 0 of 512; the gate
240/240 → 240/240. Water column region, corr_6 above: 36 × 143 × 103 u (530 k u³) → a 12 × 12 u pillar (14.8 k u³).
Spiral ceiling (the test spirals): 37 ceiling heights and 36 ceiling steps → 2 heights (the level doorways) and 0
steps (1 lintel walking down); headroom never under the corridor's 15 u.

Tests: `tests/test_stair_geometry.py` (`test_long_climb_rests_at_landings`, `test_plan_rests_at_landings`, the
spiral tests), `tests/test_shafts.py` (`test_shaft_build_is_a_waterfall_in_a_dry_stairwell`, the gate's swim tests).

</details>
