# Step 335: Water column shape

[Step 335](../pillars/P-5-look-and-feel/slices/S-335-water-column-shape/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers what you said on
[step 323](S-323-spring-curve.md): "water flow in is interesting, but the column in the room itself doesn't seem
natural as it's perfectly flat", for
[S-335-Req-1](../pillars/P-5-look-and-feel/slices/S-335-water-column-shape/requirements.md#s-335-req-1).

## What changed

The waterfall in a water column used to be a square box of water with four flat sides, like a block of glass. Now
it is round. Its sides bulge in and out a little as it falls and have small ripples, and the water's texture runs
in long streaks down it. At the top it is still square where the stream or the lip pours into it, then it rounds
off. At the bottom it spreads out into a wider splash where it hits the pool. You still swim up and down it the
same way: the water you can swim in is the same box as before, and the drawn water sits inside it.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 335.1 The water column looks like falling water

The same build as [323.1](S-323-spring-curve.md#3231-the-springs-fall-curves-with-the-stream): a human dungeon of
30 rooms. The water column on corr_15 is fed by a stream; the spring curls into the stream at the far end of the
channel, the stream runs to the column, and the column falls to its pool.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_15, labelled "water column". Stand by the column. Is it round, not a
      square box with flat sides?
- [ ] **[MUST]** Look up and down the column. Do its sides bulge in and out a little as it falls, so it doesn't look
      perfectly smooth and straight?
- [ ] **[MUST]** At the bottom, does the water spread out wider where it hits the pool, like a splash, with the pool
      all round it and no holes?
- [ ] **[MUST]** At the top, does the stream pour into the column with no gap?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top, then swim back down. Can you do both,
      as before?
- [ ] **[SHOULD]** Does the water's texture run down the column in streaks, not in squares?
- [ ] **[SHOULD]** Walk from the spring, along the stream and down to the pool. Does it all read as one flow of water?

## Known, not this step

- The water does not move: the texture stands still. Stock falls (Kedge Keep) use a moving texture; ours would need
  the export to write a scrolling material
  ([P-5 OPEN](../pillars/P-5-look-and-feel/OPEN.md)).
- The swim area is still a box, as all EverQuest water areas are. Near the column's round sides you can be "in the
  water" a little outside the drawn water.

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`_Column`, `_waterfall`, `_sheet`, `_disc`, `_pool_ring`, the `COLUMN_*` constants).

| Test | Build | Column |
|---|---|---|
| 335.1 | dungeon, 30 rooms, seed 17 | corr_15's column, fed by a stream: before, 4 flat faces (each both ways) and a square surface, 28 faces with the pool. After, 12 sides, a row every 6 u, a square top easing round over one box side, 1048 faces with the skirt and pool; its rows' mean radius 5.05 to 6.71 u (the top's square included), the box 12 u across |

The sweep: [step 139's](S-139-water-sources.md) 160 plans (dungeon and cave, 30 rooms, seeds 1-40, moderate and
dramatic) at their pinned seeds through the mesh gate (`shell_report` with corridors), before (c23fcc02) and after.

| | Before | After |
|---|---|---|
| Water columns | 76 | the same 76 |
| Faces a column (min / median / max) | 28 / 28 / 28 | 952 / 1192 / 2680 |
| Widest bow (half the spread of a row's mean radius, under the square top) | none | 0.21 / 0.27 / 0.31 u (4.0 / 5.2 / 5.9% of the radius) |
| Column points inside the swim box | all (the box) | 76 of 76 columns |
| Skirt at the pool (times the column's radius) | none | 1.37 / 1.49 / 1.58 |
| Builds through the gate | 160 of 160 | 160 of 160, every report the same as before |

Stock (read only): Kedge Keep's falls (`W2ANIM1`, an animated texture) are 238 upright faces facing every 15
degrees round (25 directions), with 28 u edges.

Tests: `tests/test_shafts.py` (`test_a_column_is_drawn_as_falling_water_not_a_box`,
`test_shaft_build_is_a_waterfall_in_a_dry_stairwell`).

</details>
