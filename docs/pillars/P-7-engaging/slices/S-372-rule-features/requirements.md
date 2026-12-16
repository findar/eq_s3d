# Requirements — S-372 Rule features (roadmap step 372)

> **STATUS: roadmap step 372, done 2026-12-16.** Drafted 2026-12-08 at master `8438fd11` by the lead.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging](../../PLAN.md).

## Introduction

The graph rewrite should make the nodes and their room types (a temple, say), so that, for example, a lava-themed dungeon's open room has some chance of different features (2026-12-08, [P-7-162](../../OPEN.md#p-7-162)). Today the rewrite rules (`rules/topology/`) make node kinds; a room's type comes from code (`semantics.kind_types`, `_THEME_KIND_TYPES`, the archetype arcs); `rules/rooms/layouts.toml` gives pillars, plinths, boulders, daises, sunken floors and pits by type with a chance and themes; and cracks, basins, seeps, lava channels and bridges, entryways and hidden walls are chosen in code. This step designs the move to rules; building it is the next step, once the user approves the design.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-372-req-1"></a>S-372-Req-1 | A design in which the graph rewrite names each node's room type (or a weighted pool of types), and one feature table gives each room its chance of each feature by the zone's theme, the room's type, its race and its shape (open or tight, size), so a new feature or theme is a rule-file edit, not code | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-372-req-2"></a>S-372-Req-2 | The design lists every feature chosen in code today, where, and how it maps into the table, and keeps today's zones reachable (same weights give the same spread), the walk gate and the solvability invariant unchanged | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
