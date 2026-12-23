# Requirements — S-455 A grammar per theme (roadmap step 455)

> **STATUS: roadmap step 455, done 2026-12-23.** Drafted 2026-12-17 at master `22f41093` by the lead.
> Serves: Priority 1; G-1, G-2
> Task index: [`tasks.md`](tasks.md) (card format). Design: [`design.md`](design.md). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging every time](../../PLAN.md).

## Introduction

[Step 390](../S-390-layout-review/design.md#proposals-ranked)'s proposal 2: each theme grows a
graph of its own, read from stock. Today fortress, tomb, mine delve and sunken ruin all grow on
the `classic_eq` base set and differ only in which side branches their wing layers claim
([step 439](../S-439-wing-budget-boss-types/tasks.md)), so for a seed the four draw the very same
room graph. A tomb should read as a long descending trunk with dead-end crypts off it (Sebilis,
Paw); a mine delve as shafts going down with branching galleries off them; a fortress as a
gatehouse into a courtyard hub with wings round it. The owner chose those three first
([step 390 decision 3](../S-390-layout-review/archive.md#decisions)). This step gives each its own
grammar, holds each grammar's shape inside a band measured against stock, and keeps what earlier
steps proved: the climax at the deep end, every build walkable, every lock solvable. Sunken
ruin, temple, wizard lair and the other themes keep their sets in this step.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-455-req-1"></a>S-455-Req-1 | Tomb, mine delve and fortress each grow from a grammar of its own, so for one seed the three draw different graphs, each reading as its motif ([design](design.md#the-three-motifs-in-graph-terms)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-455-req-2"></a>S-455-Req-2 | Each grammar's shape (loops, dead ends, depth, route share, hubs, Level changes on the route, and its motif's own measure) stays inside a band set against stock, held by a dry-run test per theme over seeds 0-39 at 16 and 30 rooms | [P-7-Req-1](../../PLAN.md#p-7-req-1), [P-7-Req-4](../../PLAN.md#p-7-req-4) |
| <a id="s-455-req-3"></a>S-455-Req-3 | What earlier steps hold still holds for the three themes: the climax is the deepest room or one link short of it (in Districts, the deepest of its District), the walk gate and the quality gate pass, gating stays solvable, the wings still find their branches, raced zones keep their great halls, and the graph-tag rates stay in their bands ([step 454](../S-454-graph-tags/tasks.md)) | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-455-req-4"></a>S-455-Req-4 | A prompt's topology words don't silently drop a theme's grammar: "branching" grows the theme's own set (the engine's fork pass does the branching); "linear" and "looped" still name their sets | [P-7-Req-2](../../PLAN.md#p-7-req-2) |
