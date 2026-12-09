# Step 368: Seep arc

[Step 368](../pillars/P-5-look-and-feel/slices/S-368-seep-arc/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers what you said on
[step 354](S-354-pour-join.md): "354.1: looks great, only thing to note is consider that eq has lower poly counts so
don't make things too smooth 354.2: not good, see my edited image for what i expect", for
[S-368-Req-1](../pillars/P-5-look-and-feel/slices/S-368-seep-arc/requirements.md#s-368-req-1) and
[S-368-Req-2](../pillars/P-5-look-and-feel/slices/S-368-seep-arc/requirements.md#s-368-req-2). It also fixes
[P-5-214](../pillars/P-5-look-and-feel/OPEN.md#p-5-214).

## What changed

Before, the water from a lip in the wall dropped straight down off the lip and then spread out into the column. A
flat round disc sat inside it, at the height you climb out of the water.

Now the water leaves the edge of the lip flat and arcs out and down into the column, like the curve you drew. The
far side of the arc comes down tight to the lip, the near side swings out wide, and they meet the round column at
its top. The flat disc is gone.

Every water column is also less smooth: its sides have 8 faces round, not 12, and it is cut into fewer rows. The
stream's pour curls the same way as before, in fewer pieces.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 368.1 The lip's water arcs into the column

The same build as [354.2](S-354-pour-join.md#3542-the-lips-water-runs-into-the-column): a human dungeon of 12
rooms. The water column on corr_6 is fed from a lip in the wall under the ceiling.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1&focus=corr_6)

- [ ] **[MUST]** Stand on the upper floor and look at the column. Does the water leave the lip and arc out and down
      into the column as one piece, like the curve you drew?
- [ ] **[MUST]** Is there no flat round top or disc on the column or inside the arc?
- [ ] **[MUST]** Is there no gap between the water over the lip and the arc, or between the arc and the column?
- [ ] **[SHOULD]** Does the column look like EverQuest water: a few flat faces, not too smooth?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top, then swim back down. Can you do both,
      as before?

## 368.2 The stream still runs into the column

The same build as [354.1](S-354-pour-join.md#3541-the-stream-runs-into-the-column): a human dungeon of 30 rooms.
The water column on corr_15 is fed by a stream.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1&focus=corr_15)

- [ ] **[MUST]** Stand on the upper floor by the stream. Does it still arc over the edge and become the column, as
      one piece of water, the way it did when you passed 354.1?
- [ ] **[SHOULD]** Does it look less smooth than before (fewer faces), without looking broken?
- [ ] **[MUST]** Swim up the column and climb out at the top, then swim back down. Can you do both, as before?

## Known, not this step

- The water does not move: the texture stands still
  ([P-5 OPEN](../pillars/P-5-look-and-feel/OPEN.md)).
- The swim area is still a box, as all EverQuest water areas are. You swim up to the same height as before, but no
  water surface is drawn there now: near the top you can be "in the water" a little outside the drawn water.
- The foam skirt and the pool round the column's foot keep their pieces, only fewer because the column has fewer
  sides.

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`_pour`, `_waterfall`, `_source`, `COLUMN_SIDES`, `COLUMN_ROW`,
`COLUMN_POUR_ROWS`).

| Test | Build | Column |
|---|---|---|
| 368.1 | dungeon, 12 rooms, seed 13 | corr_6's column, fed from a lip: before, the pour left 6 u under and 6 u in from the lip's crest, and a flat disc (12 faces) sat in it at the water line; after, it leaves the crest itself, no flat face, no gap. Faces: pour (with the lip's round) 252 -> 96, column 864 -> 320, all its water 1335 -> 555 |
| 368.2 | dungeon, 30 rooms, seed 17 | corr_15's column, fed by a stream: the same curl; pour 192 -> 96, column 816 -> 288, all its water 1231 -> 539 |

The sweep: [step 139's](S-139-water-sources.md) 160 plans (dungeon and cave, 30 rooms, seeds 1-40, moderate and
dramatic), before (a7ebdda0) and after. They hold 51 measured columns (19 fed by a stream, 32 by a lip).

| | Before | After |
|---|---|---|
| Flat faces over a column above its foot (the discs) | 384, 12 on every lip-fed column | 0 |
| Pour leaves the lip's crest (lip-fed) | 6 u under it and 6 u in, on all 32 | on it, on all 32 |
| Gap from the lip's water to the pour | 0 | 0 |
| Faces per pour (stream / lip, with the lip's round) | 192 / 252 | 96 / 96 |
| Faces per column (min / median / max) | 720 / 816-864 / 912 | 256 / 288-320 / 320 |
| All the columns' water faces | 66,013 | 27,937 |
| Walls, floors and water areas (what the walk and the gate read) | | the same on all 161 builds |

Stock's 164 falls in 32 Classic-PoP zones ([step 139's](S-139-water-sources.md) survey) draw 3 / 12 / 80 faces each and
0.09 / 0.42 / 2.8 faces a unit of height (p10 / p50 / p90); their curved tops are 1 or 2 pieces. The lip-fed column
went from 8.8 to 3.3 faces a unit of height, drawn both ways round (1.6 a side).

Tests: `tests/test_shafts.py` (`test_the_pour_and_the_column_are_one_sheet`,
`test_a_seep_comes_out_of_a_lip_and_rounds_over_its_edge`, `test_shaft_build_is_a_waterfall_in_a_dry_stairwell`).

</details>
