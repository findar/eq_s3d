# Design — S-457 Drops outside Districts (roadmap step 457)

[Requirements](requirements.md). Builds on step 31's drops ([`generators/layout.py`](../../../../../generators/layout.py)
`_place_drops`, `_drop_fit`, `_drop_height`; `geometry.drop_end`; the gate's `find_drops`) and step
454's graph layer (edge tags and `chance`, [`docs/TOPOLOGY_RULES.md`](../../../../TOPOLOGY_RULES.md)).

## The drop tag

`drop` joins the edge tags in [`generators/topology/graph.py`](../../../../../generators/topology/graph.py)
`TAGS`. It may go on any edge but a `threshold`, a `swim` or a `bridge` one, in `tags` (always) or
in a rule's `chance` (drawn off the grow's own stream, as `hidden` is). The tag says only "this link
may drop"; which end is high is settled at the build, where the floors are known. `layout_engine`
carries it to the layout with the other layer tags (`edge_tags`). The shipped base sets
(`classic_eq`, `warren`, `linear`, `tomb`, `delve`, `fortress`) and the layers set chances so that,
after the build's fit refusals, about 1 link in 10 drops over seeds 0-39 at 16 and 30 rooms
(stock's 11 % of passage ends; step 31 drew its share per link the same way). A tomb and a delve,
built going down, may drop more; a fortress fewer.

## Building the drops

`_place_drops` runs for every build with a tagged link, not only an intrusion zone. Its candidates
are the tagged links (plus an intrusion zone's cross links, drawn as today), each with a height
from `_drop_height`, from the same salted generator (`f"{seed}:drops"`), so nothing else draws
differently and a zone with no tag draws nothing. Each candidate is fitted (`_drop_fit`, which may
reverse it so it falls from the higher floor) and kept where the reach rule below holds.

## One way past a point

Today both checks demand strong connectivity: the gate's backward flood fails a room the player
can't get back from ("stranded"), and `LayoutGenerator._strongly_connected` refuses a drop that
breaks it. Both become one rule, shared:

1. every room is reached from the entrance (the forward flood, unchanged), and
2. from every room some climax room can be reached (a backward flood from every room the pacing
   marked `climax`). A room that fails is "trapped".

A zone whose pacing marked no climax keeps strong connectivity. A drop that keeps the graph
strongly connected is tried first; a drop accepted only under rule 2 leaves the zone one-way past
a point, and the sidecar lists those corridors (`oneway`) for the finishing pass. The gate's
`STRANDED` failure becomes "trapped", and every test that asserts it moves to a case that still
fails (a drop into a dead-end pocket with no climax beyond).

## Whole one-way Districts

With rule 2, an intrusion pair whose every link would drop no longer needs a return to be kept:
the return is laid where `_add_return` finds one, as today, and is no longer required. The intruder
is then entered one way as a whole as often as its links' drops say, which answers
[P-7-71](../../OPEN.md#p-7-71). An `abandoned_vs_active` zone's Threshold into an abandoned District
may drop (step 456 decision 3 left this here); its collapse (step 456) is unchanged.

## What stays

A classic-layout dungeon and a city grow no rule graph, so they keep their own draws. A build with
no drop drawn is byte-identical. Gating's solvability still holds: a lock's key is never behind a
one-way drop from the lock's side (the gating check reads the directed graph), and a gated
Threshold is never a drop.
