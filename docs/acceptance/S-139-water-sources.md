# Step 139: Water sources

[Step 139](../pillars/P-2-traversable/slices/S-139-water-sources/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers what you said on
[step 125's](S-125-water-feeds.md) seep ([125.2](S-125-water-feeds.md#1252-a-water-column-fed-by-a-seep)): "it's
hard to see what the seep is. if it's coming out of a wall or ledge i would expect some rounding of the water if
possible", for [S-139-Req-1](../pillars/P-2-traversable/slices/S-139-water-sources/requirements.md#s-139-req-1) and
[S-139-Req-2](../pillars/P-2-traversable/slices/S-139-water-sources/requirements.md#s-139-req-2). It also draws the
spring at a stream's head ([P-5-74](../pillars/P-5-look-and-feel/OPEN.md#p-5-74)).

## What changed

A seep now comes from somewhere. Near the top of the shaft, on the wall away from the corridor, a stone lip sticks
out of the wall just under the ceiling. The water comes out of the thin gap between the lip and the ceiling, runs
over the lip, and curls round its edge in a rounded bend before it falls as the waterfall.

A stream's spring is the same thing made small: a little stone lip in the corridor's wall over the end of the
channel, with water curling off it and falling into the stream. The swim up the column, the pool at its foot and
the stream are the same as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 139.1 A water column fed by a seep

The same build as [125.2](S-125-water-feeds.md#1252-a-water-column-fed-by-a-seep): a human dungeon of 12 rooms.
The water column on corr_6, from room_2 down to room_1, has nothing flat at its top, so a seep feeds it. This asks
125.2 again: can you tell where the water comes from now?

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_6, labelled "water column". Stand at its top and look into the shaft. Is
      it clear where the water comes from?
- [ ] **[MUST]** Is there a stone lip in the far wall of the shaft (the wall across from you), just under the
      ceiling, with the water coming out over it?
- [ ] **[MUST]** Does the water round over the lip's edge in a curve before it falls, not drop off it in a hard
      corner?
- [ ] **[MUST]** Does the waterfall join the curve with no gap, and run down to the pool at the bottom?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top. Can you still do it?
- [ ] **[SHOULD]** From the bottom of the shaft, looking up, does it look like a lip of rock with water pouring off
      it, not a box hanging in the air?

## 139.2 A stream's spring

The same build as [125.1](S-125-water-feeds.md#1251-a-water-column-fed-by-a-stream): a human dungeon of 30 rooms.
The water column on corr_15 is fed by a stream in a channel along the corridor's wall. The spring is at the end of
the channel away from the column.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_15, labelled "water column". Walk along the stream away from the column to
      where the channel ends. Is there a small stone lip in the wall over the end of the channel, high up under the
      ceiling, with water curling off it and falling into the stream?
- [ ] **[MUST]** Does the falling water land in the stream, with no gap between them?
- [ ] **[MUST]** Walk past the spring along the walk, and wade through the stream under it. Can you do both without
      getting stuck or bumping your head?
- [ ] **[SHOULD]** Does the spring look like the same kind of thing as the seep in 139.1, only smaller?

## Known, not this step

- The lip is a square block of stone; only the water is rounded. A rounded or rough lip would need the shaft's walls
  to be shaped too.
- The water comes out of a straight gap under the ceiling, not a crack you can see into.
- A seep where the shaft has too little room past the waterfall for a lip keeps falling from the ceiling, as before
  (2 of the 30 seeps in the sweep below: corr_9 of the dramatic dungeon and cave of 30 rooms, seed 27).

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`Source`, `seep_source`, `spring_source`, `_source`, `build_shaft`).

Builds:

| Test | Build | Source |
|---|---|---|
| 139.1 | dungeon, 12 rooms, seed 13 | corr_6's seep: lip 18 u out of the far wall, 12 u across, its top 1.5 u under the ceiling; the water rounds 6 u in 3 pieces onto the pillar, which falls from 7.5 u under the ceiling |
| 139.2 | dungeon, 30 rooms, seed 17 | corr_15's spring: lip 2.25 u out of the wall, 4.5 u along from the channel's head; the water rounds 1.1 u and falls 14.4 u into the channel |

The sweep: [step 125's](S-125-water-feeds.md) 160 plans (dungeon and cave, 30 rooms, seeds 1-40, moderate and
dramatic), each through the gate at its pinned seed, before (master 665dcae9) and after this step.

| | Before | After |
|---|---|---|
| Water columns | 54 (30 seeps, 24 streams) | the same 54 |
| Seeps with a lip | 0 (all fall from the ceiling) | 28 of 30 (2 too close to the far wall keep the ceiling) |
| Seep lip and round | | lip 2-18 u (median 18), round 3.4-6 u (median 6) in 3 pieces, 12 u across |
| Streams with a spring | 0 | 24 of 24: lip 2.25 u out, 4.5 u along, round 1.1 u, falling 14.5 u into the channel |
| Builds through the gate | 160 of 160 | 160 of 160, every report (rooms, outlines, corridors, conflicts) the same as before |

Stock (164 falls in 32 Classic-PoP zones, drawn with a falling-water texture): most start straight; 21 round over
their top in 1 or 2 straight pieces (p50 / p90), 20 / 48 u out and 14 / 26 u down (p50 / p90); 28 run as flat
water over a ledge before they fall; 18 come out of a slot under a ceiling (1.5 u in kaladima, erudnint, paineel,
citymist); the lip from the top edge to the nearest wall is 3 / 13 / 47 u (p10 / p50 / p90).

Tests: `tests/test_shafts.py` (`test_a_seep_comes_out_of_a_lip_and_rounds_over_its_edge`,
`test_shaft_build_is_a_waterfall_in_a_dry_stairwell`, `test_a_stream_feeds_a_column_from_the_level_run_at_its_top`).

</details>
