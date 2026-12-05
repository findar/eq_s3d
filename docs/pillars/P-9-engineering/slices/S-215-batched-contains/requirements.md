# Requirements — S-215 Batched contains (roadmap step 215)

> **STATUS: roadmap step 215, done 2026-12-04.** Drafted 2026-12-04 at master `ed882701` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Room faces (step 212) left: [P-9-67](../../OPEN.md#p-9-67) the room pass's cost is mostly `Outline.contains` (about 13 ms a rough build, 30 calls, about half of each fixed cost), and `check_features` still reads every standable centroid per room.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-215-req-1"></a>S-215-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
