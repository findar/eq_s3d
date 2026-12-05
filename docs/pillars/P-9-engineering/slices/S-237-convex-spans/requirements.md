# Requirements — S-237 Convex spans (roadmap step 237)

> **STATUS: roadmap step 237, done 2026-12-05.** Drafted 2026-12-05 at master `8e9a8b9b` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Grid clear (step 234) left: [P-9-74](../../OPEN.md#p-9-74) `check_features`' largest cost is `contains_grid` (about 26 of 89 ms over rough seeds 1-5); a per-Cell span for convex Cells could cut its pairs about fivefold, with its own proof the fan answers match.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-237-req-1"></a>S-237-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
