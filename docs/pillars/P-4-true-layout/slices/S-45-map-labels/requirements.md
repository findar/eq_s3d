# Requirements — S-45 Map labels and layers (roadmap step 45)

> **STATUS: roadmap step 45, ready.** Drafted 2026-11-30 at master `dc85389` by the lead, on the user, 2026-11-30: "Continue working on open items, as parallel as possible".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-4 True layout](../../PLAN.md), [P-1 Web app](../../../P-1-web-app/PLAN.md).

## Introduction

Three map items, all in the top-down map's code: [P-1-21](../../../P-1-web-app/OPEN.md#p-1-21) the map labels a District with its raw Purpose ("District 1 — corrupted_sanctum") where the page shows plain words since [step 41](../../../P-1-web-app/slices/S-41-web-followups/tasks.md); [P-4-2](../../OPEN.md#p-4-2) a wrapping District's hull overlaps its neighbour, and a label can sit under the legend; [P-4-3](../../OPEN.md#p-4-3) a map whose outline trace fails gets no layers at all.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-45-req-1"></a>S-45-Req-1 | The map names a District in the same plain words as the page | [P-4-Req-3](../../PLAN.md#p-4-req-3) |
| <a id="s-45-req-2"></a>S-45-Req-2 | No District label sits under the legend, and no District's hull covers another District's rooms | [P-4-Req-3](../../PLAN.md#p-4-req-3) |
| <a id="s-45-req-3"></a>S-45-Req-3 | A map whose outline trace fails still has every layer that doesn't need the outline, and says the outline is missing | [P-4-Req-1](../../PLAN.md#p-4-req-1) |
