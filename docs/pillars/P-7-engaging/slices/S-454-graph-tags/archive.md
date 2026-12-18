# Archive — S-454 Graph tags from rules

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Graph tags are step 454**, opened for Priority 1 ([`GOALS.md`](../../../../../GOALS.md#priority-1)): step 372's graph layer, the design's migration step 7. The lava crossing (rule C) waits on the recipe half ([P-7-162](../../OPEN.md#p-7-162)).

2. **Where each tag may go, as built** (task 1). `swim` only on an `above`/`below` edge; `breach` only between nodes whose `district` labels differ and never with `threshold`; `way_in` once, on an edge with an `entrance` end. A replacement node that keeps a matched node (same id and kind) keeps its District, which the file can't know, so its `breach` is checked when the rule is applied (`rewrite.tag_violation`), which also repeats every placement check, since a reattach can move a tagged edge.
3. **The check at rewrite** (task 1, `rewrite.tag_violation`, run in `invariant_violation`). With every `swim` and `hidden` edge out, the entrance still reaches every `deep` node; with every `hidden` edge out, it reaches every node but a secret room (a room whose only edge is hidden). The graph is undirected, so there and back are one check. Which rooms a lock needs isn't known until gating, after the layout, which keeps locks and keys off shafts and panels; at the graph the deep end stands for them, and the layout's own checks stay as the second guard. With no edge carrying the four tags it returns at once, so no build moves.
4. **The bands** (task 1, `tests/test_graph_tags.py`): rate ± 3 standard errors over seeds 1-40 at 16 rooms, `moderate`, from `scripts/rule_feature_survey.py` (`graph_rates`). A share's error is binomial and a per-zone or per-boundary count's is the mean's; either is held one count off 0, so a rate measured at 0 still has a band. Water columns are per planned stair (`steps = AUTO_STAIRS`, the pool `_choose_shafts` draws from) and entryway shapes per zone, from the Hidden walls `few` pass; hidden walls per zone at `few` and at `many`; breaches per District boundary (per Threshold) from a pass of intrusion zones, the only zones that keep them.
5. **`breach` waits for Districts in the graph** (lead, after task 1). The graph's `district` labels are not the build's Districts: `partition_districts` cuts those inside the layout after the grow, and no rule writes Districts, so no rule can tag a boundary edge. `breach` comes back when the graph grows its Districts (Priority 1's Districts that keep their loops); task 4 builds `way_in` only.

## Follow-ups

## Notes

- Task 1: [`docs/TOPOLOGY_RULES.md`](../../../../TOPOLOGY_RULES.md)'s edge `tags` row still lists only `threshold` and `bridge`; the file is outside task 1's Owns, so the close (or task 4, with its README line) adds the four tags there.
- Task 1, for tasks 2 to 4. Edge tags don't reach the layout today: only `bridge` is read, by `topology/embed.py`. A tagged edge has to be carried through `layout_engine.EngineResult` to its corridor. Two passes also change the graph after the rewrite and could leave a tagged edge the only way: `layout_engine`'s fork reshape (it keeps tagged links but moves others) and the District cut (`districts.partition_districts`, which drops cross-District edges). The layout's guards (`hidden_ways`, the shafts' `ways`) must stay.
- Task 1, for task 4. The topology graph's `district` labels are not the build's Districts: `partition_districts` cuts those in the layout, after the graph is grown, and no rule writes Districts today. So `breach` across "a District boundary" can only be read off the rule's labels for now; task 4 must decide how a rule's breach meets the layout's cut. The design puts `way_in` on the entrance node as shape weights (`way_in = { z = 1, l = 1 }`); task 1 made it an edge tag off the entrance, as its card says. Task 4 picks one.
- Task 1, for tasks 2 to 4. The spread fixture draws 480 specs a pass, about 2 s each, serially in one test worker (about 17 minutes a pass, three passes). The tests are `slow` and skipped until their task; the task that unskips one should check the time.
