# Design — S-456 Districts that keep their loops

For [S-456-Req-1](requirements.md#s-456-req-1) to [S-456-Req-3](requirements.md#s-456-req-3).

## The cut that keeps loops

`partition_districts` cuts the BFS tree from the zone entrance at `k - 1` rooms and keeps only
the tree edge into each cut room (the Threshold) between Districts. Today each cut is scored by
how close its District comes to `n / k` rooms, less a bonus when it leaves a hub. A cut whose
subtree has other links back to the rest (a loop spanning it) drops them all.

The new score puts the dropped links first: for each candidate, count the graph's edges whose
two rooms land in different Districts, less the Thresholds. Pick the fewest dropped, then the
size score as today, then the rng. A cut at a bridge (an edge on no loop) drops nothing. The
size floor (`min_district_size`) stays, so where every cut meeting it splits a loop, the cut
still happens and the loop goes. The test counts that case apart (a loop "a cut can spare" is
one some cut meeting the sizes leaves whole).

`climax_groups` in [`generators/layout_engine.py`](../../../../../generators/layout_engine.py)
cuts the zone as the layout does, to size each District's climax, so it calls the same function
with the same arguments; it must pass the relationship too once task 2 lands.

## The relationship shapes the cut

With loops kept, where the cuts go is the shape. Today the cuts are picked one at a time, each
the best of every candidate, and nothing says where the second sits against the first.

- **Sequential**: a chain. District 2's cut room lies inside District 1, so you pass through 1
  to reach 2, and the Districts follow one another down the way in.
- **Factional**: two wings off a contested middle. District 0 holds a hub (a room of three or
  more links), and every other District's cut is a child of a room in District 0, so the
  factions meet only there. With `k = 2` it is the cut off a hub.
- **Abandoned vs active**: cut as sequential, then each abandoned District (every District past
  0, [`draw_conditions`](../../../../../generators/districts.py)) is collapsed: of the links
  inside it that close a loop, about half drop, chosen by the rng after the cut so nothing
  earlier moves. A collapsed District has fewer loops and more dead ends than its active
  neighbour. The dropped links are recorded in the sidecar as collapsed passages; building
  them as blocked stubs is not this step.
- **Intrusion** keeps today's cut and breaches.

When no cut meets a relationship's shape at the size floor, the cut falls back to today's free
pick and the build notes it, as `districts_reduced` does for the count.

## What moves

Every build with Districts moves: its goldens and recorded rooms re-record. A zone without
Districts draws nothing new and must be byte-identical (`k == 1` returns before any draw).
