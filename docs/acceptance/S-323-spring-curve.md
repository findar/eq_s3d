# Step 323: Spring curve

[Step 323](../pillars/P-2-traversable/slices/S-323-spring-curve/tasks.md) is part of
[P-2, Traversable](../pillars/P-2-traversable/PLAN.md). It answers what you said on
[step 139's](S-139-water-sources.md) spring ([139.2](S-139-water-sources.md#1392-a-streams-spring)): "the stream
looks good but if possible we should curve the top of the waterfall coming down to match the stream", for
[S-323-Req-1](../pillars/P-2-traversable/slices/S-323-spring-curve/requirements.md#s-323-req-1).

## What changed

The spring's water used to curl off its little stone lip straight out from the wall, across the stream. Now it runs
along the top of the lip the way the stream flows and curls over the lip's far end, so the top of the falling water
bends the same way the stream runs, toward the water column. The fall then drops straight into the stream. The
lip, the stream, the walk beside it and the column are the same as before.

## How to test

Follow [How to run a test](README.md#how-to-run-a-test). Each test has its own link.

## 323.1 The spring's fall curves with the stream

The same build as [139.2](S-139-water-sources.md#1392-a-streams-spring): a human dungeon of 30 rooms. The water
column on corr_15 is fed by a stream in a channel along the corridor's wall. The spring is at the end of the channel
away from the column.

- [Link to test](http://localhost:5180/?mode=controls&zone_type=dungeon&room_count=30&seed=17&generate=1)

- [ ] **[MUST]** Use **Map** to find corr_15, labelled "water column". Walk along the stream away from the column to
      where the channel ends. Is there a small stone lip in the wall high up over the end of the channel, with water
      coming off it?
- [ ] **[MUST]** Does the water curl over the end of the lip that faces down the stream (toward the column), so the
      top of the fall bends the same way the stream runs?
- [ ] **[MUST]** Does the falling water land in the stream, with no gap between them?
- [ ] **[MUST]** Walk past the spring along the walk, and wade through the stream under it. Can you do both without
      getting stuck or bumping your head?
- [ ] **[SHOULD]** From the far end of the channel, looking toward the column, does the lip look like rock sticking
      out of the wall, not a box hanging in the air?

## Known, not this step

- The lip is a square block of stone; only the water is rounded
  ([P-5-75](../pillars/P-5-look-and-feel/OPEN.md#p-5-75)).
- The water comes out of a straight gap under the ceiling along the wall, not a crack you can see into
  ([P-5-75](../pillars/P-5-look-and-feel/OPEN.md#p-5-75)).
- The seep in a column with no stream ([139.1](S-139-water-sources.md#1391-a-water-column-fed-by-a-seep)) is
  unchanged: it still curls across the shaft onto the waterfall.

<details>
<summary>Reference</summary>

Code: `generators/shafts.py` (`Source`, `spring_source`, `_source`, `SPRING_JUT`, `SPRING_SPAN`, `SPRING_ROUND`).

| Test | Build | Spring |
|---|---|---|
| 323.1 | dungeon, 30 rooms, seed 17 | corr_15's spring: before, lip 2.25 u out of the wall and 4.5 u along from the channel's head, the water rounding 1.1 u across the channel and falling 13.4 u from the round's foot at 2.25 u out from the wall. After, lip 4.5 u out of the wall (half the 9 u channel) and 4.5 u along, the water running along its top and rounding 2.25 u over its downstream end in 3 pieces, then falling 12.25 u into the channel at the water line, 4.5 u downstream of the head; 13.75 u of headroom under the lip over the channel's floor |

The sweep: [step 139's](S-139-water-sources.md) 160 plans (dungeon and cave, 30 rooms, seeds 1-40, moderate and
dramatic) at their pinned seeds through the mesh gate (`shell_report` with corridors), before (c62bfaae) and after.

| | Before | After |
|---|---|---|
| Water columns | 52 (32 seeps, 20 streams) | the same 52 |
| Springs built | 20 of 20 | 20 of 20 (none dropped for headroom) |
| Spring curve | 1.1 u, across the channel | 2.25 u, downstream |
| Fall from the round's foot | 13.4 u | 12.25 u |
| Headroom under the lip (need 6 u) | 14.9 u | 13.75 u |
| Builds through the gate | 160 of 160 | 160 of 160, every report (rooms, corridors) the same as before |

Every stream in the sweep is a 9 u channel with 16 u from the channel's floor to the lip's top, so all 20 springs
measure the same.

The fall is as wide as before (4.5 u), now across the channel from the wall instead of along it. The source is
drawn in a frame turned a quarter from the leg's (`Source.along_x`), its back toward the channel's head drawn as
stone (`Source.back`), since nothing stands behind it there.

Tests: `tests/test_shafts.py` (`test_a_stream_feeds_a_column_from_the_level_run_at_its_top`).

</details>
