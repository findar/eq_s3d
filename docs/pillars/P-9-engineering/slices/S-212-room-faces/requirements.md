# Requirements — S-212 Room faces (roadmap step 212)

> **STATUS: roadmap step 212, done 2026-12-04.** Drafted 2026-12-04 at master `228d9bbf` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Outline speed 4 (step 204) left: [P-9-64](../../OPEN.md#p-9-64) the rough gate's `outline_checks` still costs 0.59 s over seeds 1-5, `_faces_in_room` 0.11 s of it profiled, as it reads every standable face's centroid once per room.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-212-req-1"></a>S-212-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
