# Step 354: Pour join

[Step 354](../pillars/P-5-look-and-feel/slices/S-354-pour-join/tasks.md) is part of
[P-5, EverQuest look and feel](../pillars/P-5-look-and-feel/PLAN.md). It answers what you said on
[step 344](S-344-column-top.md): "344.1: it doesn't transition smoothly into the column still. the furthest edge should
connect to the fall. 344.2 same problem, does not appear to transition smoothly", for
[S-354-Req-1](../pillars/P-5-look-and-feel/slices/S-354-pour-join/requirements.md#s-354-req-1).

## What changed

Before, the water that feeds the column bent down into only the near half of the column's top. Under it sat a flat
round cap, so the pour looked like a lump sitting on the column, and its far edge stopped short of the fall.

Now the pour and the column are one sheet of water. The stream leaves the edge of its channel level, arcs out over the
column, and its far edge comes down as the far side of the column. Under the edge, the near side of the water hangs
straight down. There is no cap and no gap. Where a lip in the wall feeds the column, the sheet off the lip spreads out
into the round column the same way, over a longer drop so it doesn't look like a shelf.

The box you swim in did not change. As you said, it doesn't have to match the water exactly.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 354.1 The stream runs into the column

The same build as [344.1](S-344-column-top.md#3441-the-column-fed-by-a-stream-has-a-round-top): a human dungeon of
30 rooms. The water column on corr_15 is fed by a stream.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_15, labelled "water column". Stand on the upper floor by the stream and
      look at where it goes over the edge. Does the stream arc out and become the column, as one piece of water?
- [ ] **[MUST]** Does the far edge of the pour come down as the far side of the column, with no gap?
- [ ] **[MUST]** Is there no flat round lump or step where the pour meets the column?
- [ ] **[MUST]** Go down to the bottom and look up. Does the column run up into the pour with no seam you can see?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top, then swim back down. Can you do both,
      as before?

## 354.2 The lip's water runs into the column

The same build as [344.2](S-344-column-top.md#3442-the-column-fed-from-a-lip-has-a-round-top): a human dungeon of
12 rooms. The water column on corr_6 is fed from a lip in the wall under the ceiling.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_6, labelled "water column". Stand on the upper floor and look at the
      column. Does the water off the lip spread into the round column as one piece, with no lump or step?
- [ ] **[MUST]** Does the side of the column away from the lip reach all the way up into the pour, with no gap?
- [ ] **[SHOULD]** Does the spread look like falling water, not a flat shelf?
- [ ] **[MUST]** Swim up and climb out at the top, then swim back down. Can you do both, as before?

## Known, not this step

- The water does not move: the texture stands still
  ([P-5 OPEN](../pillars/P-5-look-and-feel/OPEN.md)).
- The swim area is still a box, as all EverQuest water areas are. Near the pour you can be "in the water" a little
  outside the drawn water, or a little short of it.

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`_pour`, `_waterfall`, `COLUMN_POUR`, `COLUMN_POUR_SEEP`).

| Test | Build | Column |
|---|---|---|
| 354.1 | dungeon, 30 rooms, seed 17 | corr_15's column, fed by a stream: before, a flat round cap under the pour (12 faces), the pour open at its 2 sides (8 open edges), its far edge 8.4 u short of the fall's far side; after, no cap, no open edge, the far edge on the fall; 108 -> 238 faces over the top |
| 354.2 | dungeon, 12 rooms, seed 13 | corr_6's column, fed from a lip: the same before; after, no cap, no open edge, no gap; the sheet bends out over 11.75 u (was 5.9 u), its flattest face 34.9 deg |

The sweep: [step 139's](S-139-water-sources.md) 160 plans (dungeon and cave, 30 rooms, seeds 1-40, moderate and
dramatic), before (e6b0b2de) and after (384f04ce). They hold 52 columns (20 fed by a stream, 32 by a lip).

| | Before | After |
|---|---|---|
| Flat cap faces at the column's top | 624, 12 on every column | 0 |
| Open edges over the column's top (not the lip) | 416, 8 on every column | 0 |
| Gap from the pour's far edge to the fall's far side | 8.4 u on every column | 0 |
| Flattest face of the pour, under its lip (stream / lip) | 47.8 / 38.7 deg | 18.2 / 34.9 deg |
| Walls, floors and water areas (what the walk and the gate read) | | the same on all 161 builds |

Tests: `tests/test_shafts.py` (`test_the_pour_and_the_column_are_one_sheet`,
`test_a_column_is_drawn_as_falling_water_not_a_box`).

</details>
