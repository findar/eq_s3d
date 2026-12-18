# Requirements — S-454 Graph tags from rules (roadmap step 454)

> **STATUS: roadmap step 454, done** (closed 2026-12-17, batch `5f1c2d9b`). Drafted 2026-12-17 at master `5b8896de` by the lead.
> Serves: Priority 1; G-1, G-2
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

[Step 372](../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check)
split rule features into two layers: the graph says how rooms join and how a player moves between
them, the recipe dresses one room. The graph half is still drawn in code after the graph is laid:
which stairs become water columns (`_choose_shafts`), which corridors get a hidden wall
(`_place_hidden_walls`), which District-boundary edges are breaches, and the entryway's shape
(`_add_entryway`). So a topology rule can't ask for any of them, and a theme can't make, say, a
drowned delve that always swims down or a crypt reached only through a secret wall. This step
builds the design's migration step 7: four edge tags a rule writes, `swim`, `hidden`, `breach`
and `way_in`, a solvability check when the rule is applied, and a layout that builds what a tag
asks where it fits. The rules' weights are set from the survey so every theme's rates stay where
they are today. The lava crossing (the design's rule C) needs the recipe half's lava floor first
([P-7-162](../../OPEN.md#p-7-162)) and is not in this step.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-454-req-1"></a>S-454-Req-1 | A topology rule's edges may carry `swim`, `hidden`, `breach` and `way_in`; the loader checks where each may go (the design's table), and applying a rule that would leave the deep end, or a room a lock needs, reachable only through a `swim` or `hidden` edge is refused, as the grow's other checks refuse | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-454-req-2"></a>S-454-Req-2 | The layout builds what the tags ask: a `swim` edge's stair is a water column, a `hidden` edge's corridor gets its hidden wall, a `breach` edge is a breach (once the graph grows its own Districts: [decision 5](archive.md#decisions)), `way_in` shapes the entryway; a tagged edge whose corridor can't take it is built plain and the sidecar says so, and nothing untagged becomes one | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-454-req-3"></a>S-454-Req-3 | Each theme's rates of water columns, hidden walls, breaches and entryway shapes stay inside a spread band measured from today's builds (`scripts/rule_feature_survey.py`), held by a test per tag | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
