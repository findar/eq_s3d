# Step 125: Water feeds

[Step 125](../pillars/P-2-traversable/slices/S-125-water-feeds/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers your question on step 118's water column, "we
should also consider what appropriate transitions into a room at the same height would be for water (eg: a river
flows into the water column. maybe we need a rule?)" ([P-2-44](../pillars/P-2-traversable/OPEN.md#p-2-44)), for
[S-125-Req-1](../pillars/P-2-traversable/slices/S-125-water-feeds/requirements.md#s-125-req-1) and
[S-125-Req-2](../pillars/P-2-traversable/slices/S-125-water-feeds/requirements.md#s-125-req-2).

## What changed

A water column now gets its water the way a builder would bring it. Where the corridor runs on flat past the top of
the column, a stream comes down that flat stretch in a channel along one wall and pours over the edge into the
column. The channel is shallow: you can wade through it or step over its edge, and there is a walk beside it at
least one and a half player heights wide. The stream starts at a spring a little before the end of the corridor, so
the doorway stays dry. With a stream, the waterfall falls from the stream's level, not from the ceiling.

Where nothing flat meets the top of the column (the stairwell is at the top end of its corridor), the column keeps
its old look: water seeping down from the ceiling. The zone's sidecar says which one each column has.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 125.1 A water column fed by a stream

A human dungeon of 30 rooms. The water column on corr_24 climbs about 17 human heights, and the corridor runs on
flat past its top.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=9&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_24, labelled "water column". At its top, is there a stream in a channel
      along one wall of the corridor, running into the column?
- [ ] **[MUST]** Does the stream's water meet the column's water at the same height, with no gap or step between
      them?
- [ ] **[MUST]** Walk along the corridor beside the stream, both ways. Can you do it without falling in, and is the
      walk beside it at least as wide as you are?
- [ ] **[MUST]** Step down into the stream and out again on both sides. Can you do it without jumping or getting
      stuck?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top. Can you do it?
- [ ] **[MUST]** Is the channel closed round (no gap in its floor or walls you can see or fall through)?
- [ ] **[SHOULD]** Does the waterfall fall from the stream's level, and does the stream look like it pours into the
      column?
- [ ] **[SHOULD]** Is the doorway at the end of the corridor dry floor, with the stream starting a little before it?

## 125.2 A water column fed by a seep

A human dungeon of 12 rooms (the same build as [118.1](S-118-stair-towers.md#1181-a-long-stair-that-turns-at-every-landing)).
The water column on corr_6, from room_2 down to room_1, has its stairwell at the top end of its corridor, so nothing
flat meets its top.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=12&seed=13&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_6, labelled "water column". Is there no stream at its top?
- [ ] **[MUST]** Does the waterfall still run down from the ceiling, as before this step?
- [ ] **[MUST]** Swim up the column from the bottom and climb out at the top. Can you do it?

## Known, not this step

- The stream is shallow (1.5 units of water), shallower than stock's streams (3.5 units and up). A deeper channel you
  swim needs the walk check to treat the stream's water and the column's water as one pool
  ([archive follow-up](../pillars/P-2-traversable/slices/S-125-water-feeds/archive.md#follow-ups)).
- Only the flat stretch of the column's own corridor carries a stream; a stream does not come from the room at the
  top, or from round a corner of the corridor.

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`feed_of`, `feed_region`, `_feed_run`, `build_shaft`), `generators/layout.py`
(`_choose_shafts` adds the `feed_<corridor>` water region, `move_shaft_regions` moves it), `generators/builder.py`
(`water_feed`, the connector record's `feed`).

Builds:

| Test | Build | Column |
|---|---|---|
| 125.1 | dungeon, 30 rooms, seed 9 | corr_24, 102 u climb, stream 9 u wide, 1.5 u deep, runs 65.1 u past the pillar |
| 125.2 | dungeon, 12 rooms, seed 13 | corr_6 room_2→room_1, 102 u, seep (stairwell at the corridor's top end) |

The feed sweep: dungeon and cave, 30 rooms, seeds 1-40, moderate and dramatic (160 builds, each through the gate
at its pinned seed), before (master 2b2ec505) and after this step. The water columns are the same 81 both times.

| | Before | After |
|---|---|---|
| Columns fed by a stream | 0 | 18 (dungeon 5 moderate, 7 dramatic; cave 3 and 3) |
| Columns fed by a seep from the ceiling | 81 | 63 (52 have the stairwell at the top end of the leg; 11 a level run too short, or a corridor too narrow, for a channel and the walk) |
| Stream width / run past the pillar | | 9 u / 13-151 u (median 61 u) |
| Builds through the gate | not run (a build with no stream is built as before) | 159 of 160 (cave dramatic seed 17 fails on master too, rerun there: room_10's open seam; its column is a seep) |

Stock (45 Classic-PoP zones, water level into a drop): ten streams in akanon, guktop, gukbottom, runnyeye,
blackburrow and unrest, 23 / 44 / 58 u across (p10 / p50 / p90), water 6 / 13 / 38 u deep, falling 10-130 u.

Tests: `tests/test_shafts.py` (`test_a_stream_feeds_a_column_from_the_level_run_at_its_top`,
`test_a_column_with_no_level_run_at_its_top_is_fed_by_a_seep`).

</details>
