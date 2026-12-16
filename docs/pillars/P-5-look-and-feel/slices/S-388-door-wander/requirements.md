# Requirements — S-388 Door wander (roadmap step 388)

> **STATUS: roadmap step 388, done 2026-12-15.** Drafted 2026-12-08 at master `1b4989a4` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 EverQuest look and feel](../../PLAN.md).

## Introduction

Step 386 held a rough room's wall still for 18 u past each side of a door, which cleared the lips but failed the look: "they look too boxy on walls that connect to corridors" ([P-5-264](../../OPEN.md#p-5-264)). It also left two floor corners 0.00002 u apart in lava seed 1 room_4, which fails `test_lava_pools`' corner weld on master.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-388-req-1"></a>S-388-Req-1 | A rough room's wall leaves a door with no lip and wanders again soon after, so a wall that meets a corridor still reads rough | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
| <a id="s-388-req-2"></a>S-388-Req-2 | No two floor corners of a room lie a hair apart | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
