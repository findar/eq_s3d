# Requirements — S-161 District sync (roadmap step 161)

> **STATUS: roadmap step 161, done 2026-12-03.** Drafted 2026-11-30 at master `06ae82c8` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

Edit tint (step 80) and room edits (step 85) left: [P-6-5](../../OPEN.md#p-6-5) and [P-6-12](../../OPEN.md#p-6-12) after `remove_room` a District's `room_ids`, `entrance_room`, `climax_room` and `threshold_corridor` can name what is gone, and `add_room` must set the new room's `district`; [P-6-15](../../OPEN.md#p-6-15) the other rooms' `graph_depth` stays as it was.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-161-req-1"></a>S-161-Req-1 | After a room edit, every District and depth record names only what is there | [P-6-Req-2](../../PLAN.md#p-6-req-2) |
