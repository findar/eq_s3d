# Requirements — S-235 Tree coverage (roadmap step 235)

> **STATUS: roadmap step 235, done 2026-12-05.** Drafted 2026-12-04 at master `16f7a468` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Dense trees (step 222) left: [P-9-71](../../OPEN.md#p-9-71) at huge dense trees `check_footprints` is about 0.38 s a call: coverage about 0.22 s, `measure_opening`'s probes about 0.06 s, `_placed_triangles` about 0.04 s.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-235-req-1"></a>S-235-Req-1 | A huge wilderness with dense trees builds and checks quickly, with the same result | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
