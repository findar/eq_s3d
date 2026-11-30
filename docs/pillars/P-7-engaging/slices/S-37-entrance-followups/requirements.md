# Requirements — S-37 Entrance follow-ups (roadmap step 37)

> **STATUS: roadmap step 37, done 2026-11-29.** Drafted 2026-11-29 at master `50f223c` by the lead, while step 36 waits on the
> user's look (the user's async-validation rule). Top down, the dungeon layer's follow-ups to step 36 come next.
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars:
> [P-7 Engaging](../../PLAN.md), [P-9 Engineering](../../../P-9-engineering/PLAN.md).

## Introduction

Step 36 ([S-36](../S-36-area-followups/requirements.md)) put the scarp at the hill's reach, made cliff openings tall
for their width, and had a Tunnel past the bar try the plan's next layout. Two follow-ups are in the dungeon's move
toward the way in: [P-9-21](../../../P-9-engineering/OPEN.md#p-9-21) (that retry can plan for 80 s on a wide giant
layout) and [P-7-45](../../OPEN.md#p-7-45) (a giant's scarp host at 12 rooms always gets a Mouth, never a cliff
opening, because its top Level sits ~120 u under the scarp's foot).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-37-req-1"></a>S-37-Req-1 | The Tunnel retry plans in bounded time: a giant or dragon 30-room outdoor dungeon's planning is at most 2x the step's base on its worst unpinned run, and the worst attempt is well inside the 120 s budget | [P-9-Req-4](../../../P-9-engineering/PLAN.md#p-9-req-4) |
| <a id="s-37-req-2"></a>S-37-Req-2 | A scarp host offers a cliff opening at every race: where the face can take one, the dungeon's move toward the way in prefers the layout and Level that reach it over a Mouth cut into the face | [P-8-Req-3](../../../P-8-world/PLAN.md#p-8-req-3) |
| <a id="s-37-req-3"></a>S-37-Req-3 | Gate, bands and time: gate sweeps at master's count or better, bands at or under master's, every Tunnel at most 380 u | [P-9-Req-4](../../../P-9-engineering/PLAN.md#p-9-req-4) |
