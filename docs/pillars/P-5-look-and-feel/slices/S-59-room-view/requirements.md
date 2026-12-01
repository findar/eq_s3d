# Requirements — S-59 Room view follow-ups (roadmap step 59)

> **STATUS: roadmap step 59, ready.** Drafted 2026-11-30 at master `ce05e84` by the lead, on the user, 2026-11-30: "Keep on going".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Step 57's follow-ups: [P-5-44](../../OPEN.md#p-5-44) the page's room list has no Sites; [P-5-45](../../OPEN.md#p-5-45) a room-view reroll (and `decor_room.py` off "as built") skips the floor-cut check; [P-5-46](../../OPEN.md#p-5-46) the room view route and `decor_room.py` each redraw a room their own way.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-59-req-1"></a>S-59-Req-1 | The page's room list offers each Site beside the rooms | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
| <a id="s-59-req-2"></a>S-59-Req-2 | One room redraw, in `generators/decor/room_view.py`, used by the route and `decor_room.py`, runs the floor-cut check on every draw, rerolls included | [P-5-Req-3](../../PLAN.md#p-5-req-3) |
