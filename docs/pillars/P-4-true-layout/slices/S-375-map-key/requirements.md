# Requirements — S-375 Map key (roadmap step 375)

> **STATUS: roadmap step 375, ready.** Drafted 2026-12-08 at master `047f8e94` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-4 True-layout artifacts](../../PLAN.md).

## Introduction

The user's look at step 67 (2026-12-08): "67.2: works as expected. since we are color coded we could leave names in legend. also should make sure the legend does not overlay on rooms in map. it does in this test case" ([P-4-18](../../OPEN.md#p-4-18), [P-4-19](../../OPEN.md#p-4-19)). At seed 2003 (30 rooms, three Districts) the Map's key lies over rooms.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-375-req-1"></a>S-375-Req-1 | The Map's key never covers a room, a corridor or a label: it sits in clear space, else outside the drawn zone | [P-4-Req-1](../../PLAN.md#p-4-req-1) |
| <a id="s-375-req-2"></a>S-375-Req-2 | District names are shown in the key, each beside its colour swatch, not written over the map | [P-4-Req-1](../../PLAN.md#p-4-req-1) |
