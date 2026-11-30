# Requirements — S-43 Feature tops (roadmap step 43)

> **STATUS: roadmap step 43, queued.** Drafted 2026-11-29 at master `f8f591a` by the lead, on the user's "in certain rooms when we have a shortened pillar which appears to be used for some kind of dais, it doesn't always have a top texture causing issues" and
> "Yes, queue it". It starts once [step 38](../../../P-2-traversable/slices/S-38-vertical-travel/tasks.md) task 2
> (`generators/geometry.py`) and [step 39](../../../P-2-traversable/slices/S-39-walk-surface/tasks.md)
> (`generators/room_context.py`) have merged. Task index: [`tasks.md`](tasks.md) (card format). Decisions:
> [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md), [P-2 Traversable](../../../P-2-traversable/PLAN.md).

## Introduction

[P-5-41](../../OPEN.md#p-5-41): a Feature shorter than its room (a plinth, a short pillar, a boulder) shows no top from
above, in the viewer and in the RoF2 client. `geometry._add_solid` builds a non-walkable top as a lid facing down
(normal (0, 0, -1), clockwise from above) so that "nothing else reads as floor"; from above it is culled. A dais's top
faces up and draws. The fix has to give those tops a visible face without the walk gate, the room context or decor
taking them for floor ([P-2-3](../../../P-2-traversable/OPEN.md#p-2-3) is the same trap).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-43-req-1"></a>S-43-Req-1 | Every Feature shorter than its room has a top that draws from above, textured, in the viewer and the client | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-43-req-2"></a>S-43-Req-2 | A Feature's top that isn't a dais stays out of the walk gate's floor, the room context's floor and decor's ground | [P-2-Req-1](../../../P-2-traversable/PLAN.md#p-2-req-1) |
| <a id="s-43-req-3"></a>S-43-Req-3 | Gate, bands and time at master's or better | [P-9-Req-4](../../../P-9-engineering/PLAN.md#p-9-req-4) |
