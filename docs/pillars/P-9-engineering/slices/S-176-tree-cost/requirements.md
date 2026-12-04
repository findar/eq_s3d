# Requirements — S-176 Tree cost (roadmap step 176)

> **STATUS: roadmap step 176, done 2026-12-03.** Drafted 2026-11-30 at master `67e3f79a` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Gate speed (step 127) left: [P-9-41](../../OPEN.md#p-9-41) dense trees at huge still pay full-raster coverage arrays (about 0.14 s over 27 calls), `_near_by_object`'s concatenations and sorts (about 0.37 s) and about 0.135 s of per-tree Python in `_place`.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-176-req-1"></a>S-176-Req-1 | Dense trees cost a wilderness build little, with the same placement | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
