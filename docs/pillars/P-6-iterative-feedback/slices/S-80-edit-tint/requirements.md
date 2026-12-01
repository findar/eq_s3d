# Requirements — S-80 Edit tint (roadmap step 80)

> **STATUS: roadmap step 80, ready.** Drafted 2026-11-30 at master `3100831` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

Two edit items: [P-6-3](../../OPEN.md#p-6-3) the edit tint is a disc on classic and city rooms, and corridors aren't tinted; [P-6-5](../../OPEN.md#p-6-5) removing rooms from a districted zone could leave a District's `room_ids` stale.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-80-req-1"></a>S-80-Req-1 | The edit tint covers an edited room's floor and its corridors in every style | [P-6-Req-2](../../PLAN.md#p-6-req-2) |
| <a id="s-80-req-2"></a>S-80-Req-2 | Every edit that changes rooms keeps each District's `room_ids` true | [P-6-Req-2](../../PLAN.md#p-6-req-2) |
