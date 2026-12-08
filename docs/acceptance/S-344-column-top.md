# Step 344: Column top

[Step 344](../pillars/P-5-look-and-feel/slices/S-344-column-top/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers what you said on
[step 335](S-335-water-column-shape.md): "335: we did not address the issue, which is the top of the water column
being a sharp square", for
[S-344-Req-1](../pillars/P-5-look-and-feel/slices/S-344-column-top/requirements.md#s-344-req-1).

## What changed

Two things made the water column look like a square block.

First, the page drew a see-through blue box over every water area, the box you swim in. That box hid the round
column, so from any side you saw a tall square block of water. The page no longer draws a box over water. The box you
swim in is still there; you just don't see it.

Second, the top of the column itself was a square with rounded corners. Now the column is round all the way up.
The stream runs to the edge of its channel and curls over the edge, down into the round top of the column. Where a
lip in the wall feeds the column, the water falls off the lip and bends in to the round column. The pool at the
bottom is round too, where before it was a square.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 344.1 The column fed by a stream has a round top

The same build as [335.1](S-335-water-column-shape.md#3351-the-water-column-looks-like-falling-water): a human
dungeon of 30 rooms. The water column on corr_15 is fed by a stream.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_15, labelled "water column". Stand on the upper floor by the stream and
      look down the shaft. Is the top of the column round, with no square anywhere?
- [ ] **[MUST]** Does the stream curl over the edge of its channel and pour down into the column, with no gap?
- [ ] **[MUST]** Go down to the bottom and look up. Is the column round all the way up, not a tall square block?
- [ ] **[MUST]** Is the pool at the bottom round, not a square, where it doesn't touch a wall?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top, then swim back down. Can you do both,
      as before?
- [ ] **[SHOULD]** Turn on **Regions** (if it shows). Is there still no blue box over the water?

## 344.2 The column fed from a lip has a round top

A human dungeon of 12 rooms. The water column on corr_6 is fed from a lip in the wall under the ceiling.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_6, labelled "water column". Stand on the upper floor and look at the
      column. Does the water fall off the lip and bend in to a round column, with no square at its top?
- [ ] **[MUST]** Go down to the bottom and look up. Is the column round all the way up?
- [ ] **[SHOULD]** Is the pool at the bottom round where it doesn't touch a wall?

## Known, not this step

- The water does not move: the texture stands still
  ([P-5 OPEN](../pillars/P-5-look-and-feel/OPEN.md)).
- The swim area is still a box, as all EverQuest water areas are. Near the column's round sides you can be "in the
  water" a little outside the drawn water.

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`_Column`, `_waterfall`, `_pour`, `_patch`, `_pool_ring`, `COLUMN_POUR`,
`POOL_ROUND`), `web/src/scene.ts` (`overlayRegions`).

| Test | Build | Column |
|---|---|---|
| 344.1 | dungeon, 30 rooms, seed 17 | corr_15's column, fed by a stream: before, a blue box drawn over it and a rounded-square top (corners 29.7% past the round), a square pool; after, no box, a round top with the stream curling into it over 6 u, a round pool; 1048 -> 1141 faces |
| 344.2 | dungeon, 12 rooms, seed 13 | corr_6's column, fed from a lip: the sheet off the lip bends in to the round top |

The sweep: [step 139's](S-139-water-sources.md) 160 plans (dungeon and cave, 30 rooms, seeds 1-40, moderate and
dramatic), before (3116c18f) and after (f8e3ed9a). Today's builds hold 52 columns (20 fed by a stream, 32 by a lip).

| | Before | After |
|---|---|---|
| Square corners on the column's top (more than 25% past the round) | 208, 4 on every column | 0 |
| Free square corners on the pool's edge (off a wall) | 104, 2 on every column | 0 |
| Water boxes the page draws | 72 (every water area) | 0 |
| Faces a column (min / median / max) | 952 / 1230 / 1278 | 1045 / 1311 / 1359 |
| Builds through the gate | 160 of 160 | 160 of 160, every report the same as before |

Tests: `tests/test_shafts.py` (`test_a_column_is_drawn_as_falling_water_not_a_box`,
`test_a_stream_feeds_a_column_from_the_level_run_at_its_top`), `tests/test_region_overlay.py`.

</details>
