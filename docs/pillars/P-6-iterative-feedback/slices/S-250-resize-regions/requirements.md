# Requirements — S-250 Resize regions (roadmap step 250)

> **STATUS: roadmap step 250, done 2026-12-05.** Drafted 2026-12-05 at master `69b3c443` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-6 Iterative feedback](../../PLAN.md).

## Introduction

Lava pools (step 246) found [P-5-95](../../../P-5-look-and-feel/OPEN.md#p-5-95): a resize (`generators/resize.py`) moves rooms without their regions, so a room's water and lava stay where they were.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-250-req-1"></a>S-250-Req-1 | A resize carries every region with the room it belongs to | [P-6-Req-2](../../PLAN.md#p-6-req-2) |
