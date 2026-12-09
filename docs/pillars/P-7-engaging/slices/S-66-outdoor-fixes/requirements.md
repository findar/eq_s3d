# Requirements — S-66 Outdoor dungeon fixes (roadmap step 66)

> **STATUS: roadmap step 66, done 2026-12-09.** Drafted 2026-11-30 at master `13d6dbc` by the lead, on the user, 2026-11-30: "Keep on going maximum speed ahead".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-7 Engaging](../../PLAN.md).

## Introduction

Three outdoor-dungeon items: [P-7-53](../../OPEN.md#p-7-53) dragon, 30 rooms, moderate, seeds 15 and 17 crash in the placement retry (`math.floor` of infinity); [P-7-50](../../OPEN.md#p-7-50) human Small and Medium hosts both get the 1800 u zone since step 42; [P-7-49](../../OPEN.md#p-7-49) an approach with no mountain behind keeps the old entrance gap.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-66-req-1"></a>S-66-Req-1 | Every outdoor dungeon builds; a placement that can't fit says so instead of crashing | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
| <a id="s-66-req-2"></a>S-66-Req-2 | Each Size gets its own zone size, and every approach closes the entrance gap | [P-7-Req-1](../../PLAN.md#p-7-req-1) |
