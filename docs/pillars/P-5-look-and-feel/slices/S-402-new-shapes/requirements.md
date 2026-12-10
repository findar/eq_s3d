# Requirements — S-402 New shapes (roadmap step 402)

> **STATUS: roadmap step 402, ready.** Drafted 2026-12-10 at master `5a388f93` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Stage D of [P-5-274](../../OPEN.md#p-5-274): new room shapes as data only. Step 400 cut a hewn room from its template's parts and read the shape list from the rules, so a template in [`rules/shapes/templates.toml`](../../../../../rules/shapes/templates.toml) is now a shape everywhere. The user, 2026-12-09: "some rooms might be long and narrow, others open, and a variety of other possibilities including complex shapes like a dog bone" and "I want to ensure that lots of novel shapes work well". Within a shape there must be variety too (the user, 2026-12-10: "how do we ensure that the shapes we create, while conforming to the standard like a dog bone, can still have some variety? like if one end is larger than the other"): a template's numbers become bands drawn per room. This step adds three shapes: a dog bone (two chambers joined by a wide neck), a T, and a clover (three lobes round a middle), and gives them small weights in the room kinds they fit in each wall style's `[shapes]` table. The room kind already picks the shape there (the user, 2026-12-09: "that type should then determine the room shape").

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-402-req-1"></a>S-402-Req-1 | Three new templates (dog bone, T, clover) are data in `rules/shapes/templates.toml` and hold step 396's shape contract in every finish (rough, hewn, built), outside the known slot families | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-402-req-2"></a>S-402-Req-2 | Each wall style's `[shapes]` table draws the new shapes for the room kinds they fit (dog bone for halls, T and clover for hubs and lairs), at weights that leave today's shapes the most common; the gate's walk and quality checks hold over the same draws | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-402-req-3"></a>S-402-Req-3 | Any number in a template part may be a `[low, high]` band, drawn per room on its own (a dog bone's two ends differ), from the room's seed; a template without bands draws exactly as before, and the contract holds at the ends of every band | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
