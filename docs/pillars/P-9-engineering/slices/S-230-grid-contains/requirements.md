# Requirements — S-230 Grid contains (roadmap step 230)

> **STATUS: roadmap step 230, done 2026-12-04.** Drafted 2026-12-04 at master `688f8ac9` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Feature check (step 221) left: [P-9-70](../../OPEN.md#p-9-70) `check_features`' largest cost is the grid's `Outline.contains` (about 44 of 126 ms over rough seeds 1-5); a row-scanline test over the grid could cut it, then the dense `_clear_at` on the grid (about 24 ms).

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-230-req-1"></a>S-230-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
