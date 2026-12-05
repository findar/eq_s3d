# Requirements — S-234 Grid clear (roadmap step 234)

> **STATUS: roadmap step 234, done 2026-12-05.** Drafted 2026-12-04 at master `16f7a468` by the lead, on the user, 2026-12-01: "Keep working, never stop unless I say so".
> Task index: [`tasks.md`](tasks.md) (card format). Decisions: [`archive.md`](archive.md). Pillars: [P-9 Engineering](../../PLAN.md).

## Introduction

Grid contains (step 230) left: [P-9-72](../../OPEN.md#p-9-72) `check_features`' largest cost is now the dense `_clear_at` on the grid (about 24 of 103 ms over rough seeds 1-5), and `contains_grid`'s ~0.85 ms a room of numpy overhead.

## Requirements

| ID | Requirement | Parent |
|---|---|---|
| <a id="s-234-req-1"></a>S-234-Req-1 | The rough gate costs a build little, with the same verdicts | [P-9-Req-4](../../PLAN.md#p-9-req-4) |
