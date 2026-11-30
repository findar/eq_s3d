# Archive — S-37 Entrance follow-ups

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | The Tunnel retry plans in bounded time: an Envelope draw whose rooms miss the Envelope is rejected before its corridors, and the retry plans the tries that reach nearer the way in first (giant 30 rng 10: 77.8 to 9.3 s planning) | `89694a3`, `43eb9a3` |
| 2 | A scarp host whose plan took a Mouth is laid out short of its move, up to 3 times, so its Tunnel climbs to the face's foot and the way in is a cliff opening (`_cliff_shortfall`); scarp Mouths 18 to 1 over the measured plans | `b5e510b` |
| 3 | Gate, bands and time at the base's or better; 15 of 710 sweep zones keep a nearer try (decision 5) | `4b850bf` |
| 4 | [Acceptance section](../../../../acceptance/S-37-entrance-followups.md), rewritten 2026-11-29 as one-click cases | `38cc133`, `f6ccee5` |
| 5 | The user's look: "37 passes too" (2026-11-29) | — |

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
4. **A scarp host's Mouth is laid out short of its move for a cliff opening** (task 2, `plan_dungeon`'s `plan_at`,
   `_cliff_shortfall`). The floors are set by a top-Level room far back under the hill, not the Level depth; laid
   out back from the move they barely change, so the run the climb to the face's foot misses (plus 10 u) is taken
   off the move, up to 3 times; a cliff opening within the bar stands, else the Mouth. Non-scarp plans unchanged.
5. **The retry's order also keeps a different try in sweep plans past the bar** (task 3): human 12 s1009 and
   giant/dragon 12 s1007 (15 of the 710 sweep zones, every Size) keep the first try found under the bar, nearer the
   way in (runs 159 to 149 u, 210 to 129/107 u); every one under the bar on both sides. Accepted as task 1's order.

## Follow-ups

- [P-7-46](../../OPEN.md#p-7-46): giant 30 seed 3 (measure plan) keeps a Mouth: its Tunnel's line misses the scarp face (the flank there falls
  ~105 to 70 u over 400 u, gently); a cliff would need the layout moved across, not back (task 2).
