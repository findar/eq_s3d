# Requirements — S-222 Dense trees (roadmap step 222)

> **STATUS: roadmap step 222, done 2026-12-04.** Drafted 2026-12-04 at master `a326b7e9` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Tree tests (step 211) left: [P-9-66](../../OPEN.md#p-9-66) dense trees at huge still cost `check_footprints` about 0.49 s a call, coverage about 0.24 s, the remaining `label` about 0.15 s, `measure_opening`'s once-per-model checks about 0.11 s.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-222-req-1"></a>S-222-Req-1 | A huge wilderness with dense trees builds and checks quickly, with the same result | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
