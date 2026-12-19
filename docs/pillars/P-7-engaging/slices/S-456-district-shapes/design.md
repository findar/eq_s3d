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

## The relationship shapes the graph

Task 6. The cut above only chooses where a graph that is already grown and placed is cut:
where the loops a cut spares sit at bridges, every relationship cuts at one, keeps the same
links and draws the same plan (seeds 0-39 at 30 rooms, no theme: factional differs from
sequential by about 1 link in 32, and seeds 3 and 4 drew the same links for all three).

So the relationship goes into the graph before the placement lays it out
(`districts.shape_graph`, run by the graph engine between growing the graph and placing
it, `layout_engine.shape_districts`). The grown graph is cut as above, on a copy of the
rng, in its relationship's shape where one fits. Then every link between two Districts
goes, and each District past 0 gets one new Threshold into the room it was entered by:

- **Sequential**: from the far end of the District before it (its deepest room from its own
  way in, the room its climax is read at). The way runs through each District, past its
  climax, to reach the next: the Districts string out one past another from the entrance.
- **Factional**: every faction from one hub of District 0 (its most-linked room that stays
  under the grammar's degree cap of 4 with the factions on it, nearest the entrance on
  ties). The factions meet only there. The cut leaves District 0 a small contested
  middle: the factions are sized toward an equal share of what District 0's floor leaves.
- **Abandoned vs active**: a chain as sequential, but each abandoned District hangs from a
  side door by the way in of the District before (its door room, or the nearest room with
  a link to spare), not past its far end: the active District's far end is its own, and the
  abandoned ones were walled off where they meet it. Then its loops collapse as above.
  That puts a dead end where the far end was, so an abandoned zone has more dead ends than
  a sequential one even where its Districts have no loop to lose.
- **Intrusion**: not shaped; its breaches are the links between Districts.

Each new Threshold takes the vertical relation and the rules' tags of the link its District
was entered by in the cut, so a `drop` tag still lets an abandoned District's Threshold drop
(step 457).

The spring lays the shaped graph out, so a chain's Districts trail away from the entrance
and a factional zone's hang off its middle: no pull of its own toward the parent District
was needed. The engine hands the cut it shaped by to Job B (`EngineResult.district_cut`),
and `partition_districts` takes it (`given`) where it is still a cut of the graph Job B
holds, so the layout's Districts are the shaped ones. Its Thresholds are the graph's only
links between Districts, all bridges, so the cut drops no link and keeps every loop
(task 1), and takes its shape (task 2). The classic engine grows no graph and is not
shaped. Neither is a `linear` or `looped` zone, whose links Job B reshapes before the cut,
nor an Envelope build.

## What moves

Every build with Districts moves: its goldens and recorded rooms re-record. A zone without
Districts draws nothing new and must be byte-identical (`k == 1` returns before any draw).
