# Archive — S-37 Entrance follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **The dungeon layer's follow-ups to step 36 next** (the lead, 2026-11-29): step 36 waits on the user's look, and
   by the user's async-validation rule unblocked work goes on. P-9-21 first: task 2 lays out more tries, so the retry's
   cost is bounded before it grows.
2. **Task 1 widened to `generators/layout.py`** (the lead, 2026-11-29: ~70% of the retry's layout time is
   thrown-away draws, which also slows every outdoor layout). An Envelope draw whose rooms miss the Envelope with
   their floors fitted is rejected before the crossing, conflict and corridor passes; nothing after that point reads
   the rng, so the next draw is the one it was.
3. **The retry plans the tries that reach nearer the way in first** (task 1, `plan_dungeon`'s `retry`): by the
   footprint a layout's entrance wall leaves before the edge (`_reach_gap`), a facing not laid out read off the
   turns of those laid out at its size (`_facing_gaps`, the most of the readings), ties within a cell to the earlier
   try. Nothing is pruned: every try is still planned before none is taken to be under the bar.

## Follow-ups
