# Requirements — S-248 Jittered ground (roadmap step 248)

> **STATUS: roadmap step 248, done 2026-12-08.** Drafted 2026-12-05 at master `69b3c443` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-5 Look and feel](../../PLAN.md).

## Introduction

Texture transitions (step 247) found Classic outdoor zones never step a ground change on the grid: they paint it into two-surface tiles, and GoD on fades it over one triangle. Ours steps quad by quad. Its cheap fallback is [P-5-100](../../OPEN.md#p-5-100): break the per-quad staircase in `ground_materials` with value noise over a few quads. Toward the user's "long term consider transitioning areas better" (2026-12-05).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-248-req-1"></a>S-248-Req-1 | Where wilderness ground changes from one material to another, the line wanders naturally instead of stepping along the grid | [P-5-Req-1](../../PLAN.md#p-5-req-1) |
