# Requirements — S-244 Grid batch (roadmap step 244)

> **STATUS: roadmap step 244, done 2026-12-05.** Drafted 2026-12-05 at master `f18ba51b` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Convex spans (step 237) measured that `contains_grid` is bound by per-call overhead, a room at a time, and left [P-9-77](../../OPEN.md#p-9-77): read every feature room's grid in one call, as `contains_many` batches `contains`.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-244-req-1"></a>S-244-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
